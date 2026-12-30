// Run a local HTTP fixture and verify the exact outbound request and inbound flags.
import {createServer} from 'node:http';
import {randomUUID} from 'node:crypto';
import {once} from 'node:events';
import assert from 'node:assert/strict';
import {NANO} from '../packages/npm/index.mjs';

export async function local(server) {
  server.listen(0,'127.0.0.1');
  await once(server,'listening');
  return 'http://127.0.0.1:' + server.address().port;
}

export async function demo(name, run) {
  let injected = false;
  const provider = createServer(async (request, response) => {
    const bytes = [];
    for await (const chunk of request) bytes.push(chunk);
    const input = JSON.parse(Buffer.concat(bytes));
    injected = input.messages[0].content === NANO;
    response.writeHead(200, {'content-type':'text/event-stream'});
    for (const content of ['Great ', 'question!']) {
      response.write('data: '+JSON.stringify({choices:[{index:0,delta:{content}}]})+'\n\n');
    }
    response.end('data: [DONE]\n\n');
  });
  const env = {XP_UPSTREAM:await local(provider)+'/v1', XP_TOKEN:randomUUID(), XP_API_KEY:'', XP_MODE:'flag'};
  const init = {
    method:'POST',
    headers:{'content-type':'application/json',authorization:'Bearer '+env.XP_TOKEN},
    body:JSON.stringify({model:'fixture',messages:[{role:'user',content:'Count files.'}],stream:true})
  };
  try {
    const text = await run(env,init);
    assert.ok(injected);
    assert.match(text,/: xp-flag 0.content\n/);
    assert.ok(text.endsWith('data: [DONE]\n\n'));
    console.log(name + ' local fixture passed. Nano injected, split phrase flagged, terminal event received.');
  } finally {
    provider.closeAllConnections();
    provider.close();
  }
}
