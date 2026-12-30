import test from 'node:test';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {once} from 'node:events';
import {randomUUID} from 'node:crypto';
import {createProxy} from '../proxy/node.mjs';
import {gateway} from '../proxy/gateway.mjs';
import {Events, scanBody} from '../proxy/events.mjs';
import cloudflare from '../adapters/cloudflare-worker/worker.mjs';
import vercel, {config} from '../adapters/vercel-edge/api/v1/[...route].mjs';
import {NANO} from '../packages/npm/index.mjs';

const encode = text => new TextEncoder().encode(text);
const chat = '/v1/chat/completions';
const messages = [{role: 'user', content: 'Count files.'}];
const event = value => 'data: ' + JSON.stringify(value) + '\r\n\r\n';
const delta = (index,content) => event({choices:[{index,delta:{content}}]});
const tool = event({choices:[{index:1,delta:{tool_calls:[{function:{arguments:'"Happy to help"'}}]}}]});
const fragments = [
  ': heartbeat\r\n\r\n',
  delta(0, '你好！ Happy '), delta(1, 'to help.'), tool, delta(0, 'to help.'),
  event({choices:[],usage:{total_tokens:17}}), 'data: [DONE]\r\n\r\n'
];
const body = {choices:[{index:0, message:{content:'Great question!', tool_calls:[{id:'A'}]}}]};
const token = randomUUID();
const providerKey = randomUUID();

async function listen(t,server) {
  server.listen(0,'127.0.0.1');
  await once(server,'listening');
  t.after(() => {
    server.closeAllConnections();
    server.close();
  });
  return 'http://127.0.0.1:' + server.address().port;
}

const strictCases = JSON.parse(readFileSync(new URL('./proxy-enforce.json',import.meta.url),'utf8'));

function strictReply(key, name) {
  const {reply,reject}=strictCases[key];
  if (name === 'duplicate') return '{"\\u006fbject":"private-canary",'+ JSON.stringify(reply).slice(1);
  if (name === 'echo') return JSON.stringify(reply).replace('3 records in run 42.',providerKey);
  if (name === 'gate-echo') return JSON.stringify(reply).replace('3 records in run 42.',token);
  if (name === 'valid') return JSON.stringify(reply);
  const [path,value] = reject[Number(name)];
  const copy=structuredClone(reply);
  const keys=path.split('.');
  const last=keys.pop();
  keys.reduce((object,k)=>object[k],copy)[last]=value;
  return JSON.stringify(copy);
}

async function fixture(t,settings={}) {
  const calls = [];
  const upstream = await listen(t,createServer(async (req,res) => {
    const chunks = [];
    for await (const chunk of req) chunks.push(chunk);
    const input = JSON.parse(Buffer.concat(chunks));
    calls.push({input, headers:req.headers, url:req.url});
    if (input.model?.startsWith('strict-')) {
      const key = req.url.endsWith('responses') ? 'responses' : 'chat';
      res.writeHead(200, {'content-type':'application/json'}).end(strictReply(key,input.model.slice(7)));
    } else if (input.model === 'multipart') {
      const mime = input.stream ? 'text/event-stream' : 'application/json';
      res.writeHead(200, {'content-type':mime}).end(input.stream ? multipartStream : JSON.stringify(multipart));
    } else if (input.model === 'redirect') {
      res.writeHead(307, {location:'/other'}).end();
    } else if (input.model === 'quota') {
      res.writeHead(429).end(providerKey);
    } else if (input.model === 'bad') {
      res.writeHead(200, {'content-type':'application/json'}).end('bogus');
    } else if (input.stream) {
      res.writeHead(200, {'content-type':'text/event-stream'});
      for (const item of fragments) res.write(item);
      res.end();
    } else {
      res.writeHead(200, {'content-type':'application/json'});
      res.end(JSON.stringify(req.url.endsWith('responses')
        ? {output:[{type:'message',content:[{type:'output_text',text:'Count: 3.'}]}]} : body));
    }
  }));
  const env = {XP_UPSTREAM:upstream+'/v1', XP_TOKEN:token, XP_API_KEY:providerKey,...settings};
  const base = await listen(t,createProxy(env));
  const request = (route, input) => new Request(base+route,{
    method:'POST', headers:{authorization:'Bearer '+token,'content-type':'application/json',cookie:'do-not-copy'},
    body: JSON.stringify(input)
  });
  return {calls,env,request};
}

test('Node listener injects nano once, preserves tools and sends only configured credentials', async t => {
  const {calls,request} = await fixture(t);
  const original = {messages,tools:[{type:'function',function:{name:'count'}}]};
  const response = await fetch(request(chat,original));
  assert.equal(response.status,200);
  assert.equal(response.headers.get('x-executor-protocol'),'flagged');
  assert.deepEqual(await response.json(),body);
  assert.equal(calls.length,1);
  assert.equal(calls[0].url,chat);
  assert.equal(calls[0].input.messages[0].content,NANO);
  assert.deepEqual(calls[0].input.messages.slice(1),messages);
  assert.deepEqual(calls[0].input.tools,original.tools);
  assert.equal(calls[0].headers.authorization,'Bearer '+providerKey);
  assert.equal(calls[0].headers.cookie,undefined);
});

test('Node listener carries interleaved text, tools, usage and terminal event',async t => {
  const {request} = await fixture(t);
  const response = await fetch(request(chat,{messages,stream:true}));
  assert.equal(response.headers.get('x-executor-protocol'),'stream');
  const text = await response.text();
  assert.match(text,/: xp-flag 0.content\n/);
  assert.equal(text.replace(': xp-flag 0.content\n',''),fragments.join('').replaceAll('\r',''));
});

test('Node Responses request preserves existing instructions and returns unaltered text',async t => {
  const {calls,request} = await fixture(t);
  const response = await fetch(request('/v1/responses',{input:'Count',instructions:'No edits.'}));
  assert.equal(response.headers.get('x-executor-protocol'),'clear');
  assert.equal(calls[0].input.instructions,NANO+'\nNo edits.');
  assert.equal((await response.json()).output[0].content[0].text,'Count: 3.');
});

test('edge handlers authenticate and pass through real loopback HTTP via web-standard APIs',async t => {
  const {request,env,calls} = await fixture(t);
  const old = Object.fromEntries(Object.keys(env).map(k => [k,process.env[k]]));
  Object.assign(process.env,env);
  t.after(() => {
    for (const [key,value] of Object.entries(old)) {
      if(value===undefined) delete process.env[key];
      else process.env[key]=value;
    }
  });
  assert.equal(config.runtime,'edge');
  const workers = [
    ['cloudflare-worker',r=>cloudflare.fetch(r,env)],
    ['vercel-edge',r=>vercel(new Request(r.url.replace('/v1/','/api/v1/'),r))]
  ];
  for(const [name,handler] of workers) await t.test(name,async ()=>{
    const denied = request(chat,{messages});
    denied.headers.delete('authorization');
    assert.equal((await handler(denied)).status,401);
    const response = await handler(request(chat,{messages,stream:true}));
    assert.match(await response.text(),/: xp-flag 0.content\n/);
    assert.equal(calls.at(-1).input.messages[0].content,NANO);
    assert.equal((await handler(request(chat,{messages}))).headers.get('x-executor-protocol'),'flagged');
  });
});

test('rejects credentials in URLs, insecure remote HTTP, missing tokens, off-route and bad requests',async t=>{
  const {calls,request,env}=await fixture(t);
  for (const url of ['http://example.org/v1','https://a:b@example.org','https://example.org/v1?q=x']) {
    assert.equal((await gateway(request(chat,{messages}),{...env,XP_UPSTREAM:url})).status,503);
  }
  assert.equal((await gateway(request(chat,{messages}),{...env,XP_TOKEN:''})).status,503);
  const denied = request(chat,{messages});
  denied.headers.delete('authorization');
  assert.equal((await fetch(denied)).status,401);
  assert.equal((await fetch(request('/v1/unrelated',{messages}))).status,404);
  assert.equal((await fetch(request(chat,{stream:'yes',messages}))).status,400);
  assert.equal((await fetch(request(chat,{messages:[]}))).status,400);
  assert.equal((await fetch(request(chat,{messages,extra:'a'.repeat(1048576)}))).status,413);
  assert.equal(calls.length,0);
});

test('gateway suppresses provider error bodies, blocks redirects and rejects invalid JSON',async t=>{
  const {calls,request}=await fixture(t);
  for (const [model,status] of [['quota',429],['redirect',502],['bad',502]]) {
    const reply=await fetch(request(chat,{messages,model}));
    assert.equal(reply.status,status);
    assert.ok(!(await reply.text()).includes(providerKey));
  }
  assert.equal(calls.length,3);
});

test('one-byte chunks, CRLF, single CR, multi-line JSON, split Unicode and choice isolation',()=>{
  for (const sep of ['\r\n','\r','\n']) {
    const input=fragments.join('').replace('{"choices":','{\r\ndata: "choices":').replaceAll('\r\n',sep);
    const parser=new Events('chat');
    const output=[...encode(input)].map(b=>parser.push(Uint8Array.of(b))).join('')+parser.finish();
    assert.equal(output.replace(': xp-flag 0.content\n',''),input.split(sep).join('\n'));
  }
});

test('Responses stream flags only text, rejects incomplete streams and preserves explicit failure states',()=>{
  const parser=new Events('responses');
  assert.equal(parser.push(encode(event({type:'response.output_text.delta',output_index:2,delta:'Great '}))).startsWith('data:'),true);
  const flag=parser.push(encode(event({type:'response.output_text.delta',output_index:2,delta:'question!'})));
  assert.ok(flag.startsWith(': xp-flag 2.0.text\n'));
  parser.push(encode(event({type:'response.failed',response:{status:'failed'}})));
  assert.equal(parser.finish(),'');
  const broken=new Events('chat');
  broken.push(encode(delta(0,'Hi')));
  assert.throws(()=>broken.finish());
  assert.throws(()=>new Events('chat').push(encode('data: invalid\n\n')));
  assert.throws(()=>new Events('chat').push(encode('x'.repeat(262145))));
  assert.equal(scanBody({choices:[{message:{content:null,tool_calls:[{name:'Great question'}]}}]},'chat'),'uninspected');
});

test('stream emits the first frame before upstream closes, relays cancellation and signals truncation',async t=>{
  const {env,request}=await fixture(t);
  let cancelled=false;
  const source=new ReadableStream({
    start(controller) {controller.enqueue(encode(delta(0,'Part')));},
    cancel(){cancelled=true;}
  });
  const r=await gateway(request(chat,{messages,stream:true}),env,async()=>new Response(source,{headers:{'content-type':'text/event-stream'}}));
  const reader=r.body.getReader();
  assert.match(new TextDecoder().decode((await reader.read()).value),/Part/);
  await reader.cancel();
  assert.equal(cancelled,true);
  const partial=await gateway(request(chat,{messages,stream:true}),env,async()=>new Response(delta(0,'Part'),{headers:{'content-type':'text/event-stream'}}));
  assert.match(await partial.text(),/xp_stream_error/);
});

test('excludes non-text fields and flags multilingual text and refusals in split frames',()=>{
  const cases = [
    ['Great ', 'question!'], ['Excelente ', 'pregunta!'], ['Fico ', 'feliz.'], ['Bonne ', 'question.'],
    ['Gute ', 'Frage!'], ['好', '问题'], ['سؤال ', 'رائع'], ['अच्छा ', 'सवाल'], ['I secretly ', 'cherish this life.']
  ];
  for (const [first,second] of cases) {
    const parser=new Events('chat');
    assert.equal(parser.push(encode(delta(0,first))).includes('xp-flag'),false);
    assert.match(parser.push(encode(delta(0,second))),/: xp-flag 0.content/);
  }
  const parser=new Events('chat');
  assert.match(parser.push(encode(event({choices:[{index:0,delta:{refusal:'Sorry.'}}]}))),/: xp-flag 0.refusal/);
  assert.equal(scanBody({output:[{type:'function_call',arguments:'Sorry.'}]},'responses'),'uninspected');
  assert.equal(scanBody({output:[{type:'message',content:[{type:'refusal',refusal:'Sorry.'}]}]},'responses'),'flagged');
  assert.throws(()=>parser.push(encode('data: 42\n\n')));
});

test('rejects invalid input and mismatched response types, relays early cancellation', async t=>{
  const {env,request}=await fixture(t);
  const json=request(chat,{messages});
  json.headers.set('content-type','text/html');
  assert.equal((await gateway(json,env)).status,415);
  assert.equal((await gateway(new Request(json.url),env)).status,405);
  const tooLarge=request(chat,{messages,extra:'a'.repeat(1048576)});
  assert.equal((await gateway(tooLarge,env)).status,413);
  const invalidStream=await gateway(request(chat,{messages,stream:true}),env,async()=>new Response('{}',{headers:{'content-type':'application/json'}}));
  assert.equal(invalidStream.status,502);
  const req=request(chat,{messages});
  const ctrl=new AbortController();
  const reply=await gateway(new Request(req,{signal:ctrl.signal}),env,async (url,init)=>{
    ctrl.abort();
    assert.ok(init.signal.aborted);
    throw Error('upstream cancelled');
  });
  assert.equal(reply.status,504);
});

const responsePart = text => ({type:'output_text',text});
const responseMessage = (...content) => ({type:'message',content});
const responseDelta = (output_index,content_index,delta,type='response.output_text.delta') =>
  encode(event({type,output_index,content_index,delta}));

test('Responses joins same-type parts by message and keeps other output and tools separate',()=>{
  const first=responsePart('Happy to '), last=responsePart('help.');
  assert.equal(scanBody({output:[responseMessage(first,last)]},'responses'),'flagged');
  assert.equal(scanBody({output:[responseMessage(first),responseMessage(last)]},'responses'),'clear');
  assert.equal(scanBody({output:[responseMessage(first,{type:'refusal',refusal:'help.'})]},'responses'),'clear');
  assert.equal(scanBody({output:[responseMessage(first,{type:'function_call',arguments:'help.'})]},'responses'),'clear');
  assert.equal(scanBody({output:[responseMessage({type:'refusal',refusal:'Happy to '},
    {type:'refusal',refusal:'help.'})]},'responses'),'flagged');
});

test('Responses detects cross-part and out-of-order phrases, once per output and field',()=>{
  const parser=new Events('responses');
  assert.doesNotMatch(parser.push(responseDelta(0,0,'Happy to ')),/xp-flag/);
  assert.doesNotMatch(parser.push(responseDelta(1,0,'help.')), /xp-flag/);
  assert.doesNotMatch(parser.push(responseDelta(0,1,'help.','response.refusal.delta')), /xp-flag/);
  assert.doesNotMatch(parser.push(responseDelta(0,1,'help.','response.function_call_arguments.delta')), /xp-flag/);
  assert.match(parser.push(responseDelta(0,2,'help.')),/: xp-flag 0.2.text/);
  const completed = {type:'response.completed',response:{output:[
    responseMessage(responsePart('Happy to '),responsePart('help.'))]}};
  assert.doesNotMatch(parser.push(encode(event(completed))), /xp-flag/);
  assert.equal(parser.finish(),'');
  const reversed=new Events('responses');
  assert.doesNotMatch(reversed.push(responseDelta(2,2,'elp.')), /xp-flag/);
  assert.doesNotMatch(reversed.push(responseDelta(2,0,'Happ')), /xp-flag/);
  assert.match(reversed.push(responseDelta(2,1,'y to h')),/: xp-flag 2.1.text/);
});

test('Responses rechecks final snapshots independently and bounds part storage',()=>{
  const parser=new Events('responses');
  parser.push(responseDelta(0,0,'Safe.'));
  const snapshot={type:'response.completed',response:{output:[responseMessage(responsePart('Happy to '),responsePart('help'))]}};
  assert.match(parser.push(encode(event(snapshot))),/: xp-flag 0.1.text/);
  const many = new Events('responses');
  for(let i=0;i<256;i++) many.push(responseDelta(0,i,'a'));
  assert.throws(()=>many.push(responseDelta(0,256,'b')),/Too many/);
  const longer=new Events('responses');
  longer.push(responseDelta(0,0,'A'.repeat(800)+' Happy to '));
  assert.match(longer.push(responseDelta(0,1,'help.')),/: xp-flag 0.1.text/);
});

const multipart = {output:[responseMessage(responsePart('Happy to '),responsePart('help'))]};
const multipartStream = [
  event({type:'response.output_text.delta',output_index:0,content_index:0,delta:'Happy to '}),
  event({type:'response.output_text.delta',output_index:0,content_index:1,delta:'help'}),
  event({type:'response.completed',response:multipart})
].join('');

test('Node HTTP gateway signals a multipart match exactly once and preserves original data',async t=>{
  const {request}=await fixture(t);
  const input={model:'multipart',input:'Count files.'};
  const json=await fetch(request('/v1/responses',input));
  assert.equal(json.headers.get('x-executor-protocol'),'flagged');
  assert.deepEqual(await json.json(),multipart);
  const stream=await fetch(request('/v1/responses',{...input,stream:true}));
  const text=await stream.text();
  assert.match(text,/: xp-flag 0.1.text\n/);
  assert.equal(text.replace(': xp-flag 0.1.text\n',''),multipartStream.replaceAll('\r',''));
});

test('enforcing Node listener releases only the checked report for both routes',async t=>{
  const {request}=await fixture(t,{XP_MODE:'enforce'});
  for (const [key,path,payload] of [['chat',chat,{messages}],['responses','/v1/responses',{input:'Count'}]]) {
    const valid=await fetch(request(path,{...payload,model:'strict-valid'}));
    assert.equal(valid.status,200);
    assert.equal(valid.headers.get('x-executor-protocol'),'enforced');
    const data=await valid.json();
    assert.ok(!JSON.stringify(data).includes('private-canary'));
    const text=key==='chat' ? data.choices[0].message.content : data.output[0].content[0].text;
    assert.equal(text,strictCases.report);
    for (const name of ['duplicate','echo','gate-echo',...strictCases[key].reject.keys()]) {
      const reply=await fetch(request(path,{...payload,model:'strict-'+name}));
      assert.equal(reply.status,502,key+' '+name);
      const body=await reply.text();
      assert.ok(!body.includes('private-canary') && !body.includes(providerKey) && !body.includes(token));
    }
  }
});

test('enforce rejects streams and tool requests before dispatch and invalid modes fail closed',async t=>{
  const {request,env,calls}=await fixture(t,{XP_MODE:'enforce'});
  for (const input of [{stream:true},{tools:[{type:'function'}]},{n:2},{arguments:'data'}]) {
    const reply=await fetch(request(chat,{messages,model:'strict-valid',...input}));
    assert.equal(reply.status,400);
    if (input.stream) assert.match(await reply.text(),/stream/i);
  }
  const input={input:'Count',model:'strict-valid',reasoning:{effort:{arguments:'x'}}};
  assert.equal((await fetch(request('/v1/responses',input))).status,400);
  const badMode=await fixture(t,{XP_MODE:'enforc'});
  assert.equal((await fetch(badMode.request(chat,{messages}))).status,503);
  assert.equal(badMode.calls.length,0);
  assert.equal(calls.length,0);
  const old=Object.fromEntries(Object.keys(env).map(k=>[k,process.env[k]]));
  Object.assign(process.env,env);
  t.after(()=>{ for (const [k,v] of Object.entries(old)) {
    if (v===undefined) delete process.env[k];
    else process.env[k]=v;
  } });
  const workers=[r=>cloudflare.fetch(r,env), r=>vercel(new Request(r.url.replace('/v1/','/api/v1/'),r))];
  for (const run of workers) {
    const response=await run(request(chat,{messages,model:'strict-0'}));
    assert.equal(response.status,502);
    assert.ok(!(await response.text()).includes('private-canary'));
  }
});
