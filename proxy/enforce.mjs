// Rebuild accepted replies from the checked text only.
import {lint,parseReport} from '../packages/npm/index.mjs';

export const REPLY_ERROR = 'Provider output withheld. Expected one complete four-line report passing language checks.';
const REQUEST_ERROR = 'XP_MODE=enforce accepts one text-only request without tools';
const fields = ['model','stream','temperature','top_p','seed','n','reasoning_effort'];
const routes = {
  chat:['messages','max_tokens','max_completion_tokens'],
  responses:['input','instructions','max_output_tokens','reasoning']
};
const unsafe = ['arguments','function_call','tool_call','tool_call_id','refusal','incomplete_details',
  'audio','error','action','function','output_text','delta'];
const lists = ['tool_calls','tools','functions','annotations'];

function check(condition) {
  if (!condition) throw Error('Rejected text envelope');
}

// JSON.parse validates syntax but keeps only the last duplicate. Compare decoded keys in each object.
export function decode(raw) {
  const value = JSON.parse(raw);
  const stack = [];
  for (let i=0; i<raw.length; i++) {
    if (raw[i]==='{') {
      check(stack.length < 512);
      stack.push(new Set());
    }
    if (raw[i]==='}') stack.pop();
    if (raw[i]!=='"') continue;
    const start = i++;
    while (raw[i]!=='"') {
      if (raw[i]==='\\') i++;
      i++;
    }
    let next = i+1;
    while (next<raw.length && /\s/u.test(raw[next])) next++;
    if (raw[next]!==':') continue;
    const key = JSON.parse(raw.slice(start,i+1));
    const keys = stack.at(-1);
    check(!keys.has(key));
    keys.add(key);
  }
  return value;
}

export function requestError(data,mode) {
  if (data.stream) return 'XP_MODE=enforce requires stream=false so the full reply can be checked';
  const allowed = new Set([...fields,...routes[mode]]);
  if (Object.keys(data).some(k=>!allowed.has(k)) || ('n' in data && data.n!==1) ||
      typeof data.model!=='string' || !data.model.trim()) return REQUEST_ERROR;
  if ('reasoning' in data && (!data.reasoning || typeof data.reasoning!=='object' ||
      Array.isArray(data.reasoning) || Object.keys(data.reasoning).some(k=>k!=='effort') ||
      ('effort' in data.reasoning && typeof data.reasoning.effort!=='string'))) return REQUEST_ERROR;
  if (Object.entries(data).some(([k,v])=>!['messages','input','reasoning'].includes(k)
      && v!==null && typeof v==='object')) return REQUEST_ERROR;
  const messages = mode==='chat' ? data.messages : data.input;
  if (typeof messages==='string') return messages.trim() ? null : REQUEST_ERROR;
  if (!messages.length || messages.some(m=>!m || Object.keys(m).length!==2 ||
      !['user','system','developer','assistant'].includes(m.role) || typeof m.content!=='string')) return REQUEST_ERROR;
  return null;
}

function plain(obj) {
  check(obj && typeof obj==='object' && !Array.isArray(obj));
  check(unsafe.every(k=>obj[k]==null));
  check(lists.every(k=>obj[k]==null || (Array.isArray(obj[k]) && obj[k].length===0)));
  check(!('status' in obj) || obj.status==='completed');
  return obj;
}

function one(items) {
  check(Array.isArray(items) && items.length===1);
  return plain(items[0]);
}

function checked(text, credentials) {
  check(typeof text==='string' && !/[\ud800-\udfff]/u.test(text));
  check(!credentials.some(key => key && text.includes(key)));
  parseReport(text);
  check(!lint(text).length);
  return text;
}

export function release(data, mode, credentials=[]) {
  plain(data);
  check(!('content' in data || 'message' in data));
  if (mode==='chat') {
    check((!('object' in data) || data.object==='chat.completion') && !('output' in data));
    const choice = one(data.choices);
    check(choice.index===0 && choice.finish_reason==='stop');
    const msg = plain(choice.message);
    check(msg.role==='assistant');
    const message = {role:'assistant',content:checked(msg.content, credentials)};
    return {object:'chat.completion',choices:[{index:0,finish_reason:'stop',message}]};
  }
  check((!('object' in data) || data.object==='response') && !('choices' in data) && data.status==='completed');
  const item = one(data.output);
  check(item.type==='message' && item.role==='assistant' && item.status==='completed');
  const part = one(item.content);
  check(part.type==='output_text');
  const content = {type:'output_text',text:checked(part.text, credentials),annotations:[]};
  const output = {type:'message',status:'completed',role:'assistant',content:[content]};
  return {object:'response',status:'completed',output:[output]};
}
