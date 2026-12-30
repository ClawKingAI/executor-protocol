// A single Fetch handler for Node, Cloudflare Workers and Vercel Edge.
import {inject, NANO} from '../packages/npm/index.mjs';
import {eventStream, scanBody} from './events.mjs';
import {decode,requestError,release,REPLY_ERROR} from './enforce.mjs';

const ROUTES = new Map([['/v1/chat/completions','chat'], ['/v1/responses','responses']]);
const HEADER = 'x-executor-protocol';
const COMMON = {'cache-control':'no-store, no-transform', 'x-content-type-options':'nosniff'};
const encoder = new TextEncoder();
const statusText = {
  400:'Invalid JSON or request fields', 401:'Missing or incorrect gateway token',
  404:'Route unavailable', 405:'Only POST is supported', 413:'Request exceeds 1 MiB',
  415:'Expected application/json', 429:'Gateway rate limit reached', 502:'Invalid upstream response',
  503:'Invalid gateway configuration', 504:'Upstream timeout'
};

function error(status, message = statusText[status]) {
  return new Response(JSON.stringify({error:{type:'xp_gateway_error', message}}),
    {status, headers:{...COMMON, 'content-type':'application/json'}});
}

function target(env, mode) {
  const url = new URL(env.XP_UPSTREAM);
  const local = ['localhost','127.0.0.1','[::1]'].includes(url.hostname);
  if (url.username || url.password || url.hash || url.search ||
      (url.protocol !== 'https:' && !(local && url.protocol === 'http:'))) throw Error('Invalid upstream');
  if (!/^[\x21-\x7e]{16,512}$/.test(env.XP_TOKEN ?? '')) throw Error('Invalid token');
  if (env.XP_API_KEY && !/^[\x21-\x7e]+$/.test(env.XP_API_KEY)) throw Error('Invalid provider key');
  url.pathname = url.pathname.replace(/\/+$/, '') + (mode === 'chat' ? '/chat/completions' : '/responses');
  return url;
}

function authorized(header, token) {
  const actual = encoder.encode(header ?? '');
  const expected = encoder.encode('Bearer ' + token);
  let difference = actual.length ^ expected.length;
  for (let i=0; i<expected.length; i++) difference |= (actual[i] ?? 0) ^ expected[i];
  return difference === 0;
}

// A per-process ceiling. Shared deployments also require a platform-wide limit.
let windowStart = 0;
let count = 0;
function limited() {
  const now = Date.now();
  if (now - windowStart >= 60000) {
    windowStart = now;
    count = 0;
  }
  return ++count > 120;
}

class SizeLimit extends Error {}

async function readText(stream, limit) {
  if (!stream) throw Error('Missing body');
  const reader = stream.getReader();
  const decoder = new TextDecoder('utf-8', {fatal:true});
  let length = 0;
  let text = '';
  try {
    for (;;) {
      const {done,value} = await reader.read();
      if (done) return text + decoder.decode();
      length += value.byteLength;
      if (length > limit) throw new SizeLimit();
      text += decoder.decode(value,{stream:true});
    }
  } catch (reason) {
    await reader.cancel().catch(() => {});
    throw reason;
  }
}

export function prepare(data, mode) {
  if (!data || typeof data !== 'object' || Array.isArray(data) ||
      ('stream' in data && typeof data.stream !== 'boolean')) throw Error('Invalid input');
  if (mode === 'chat') {
    if (!Array.isArray(data.messages) || !data.messages.length ||
        data.messages.some(m => typeof m?.role !== 'string')) throw Error('Invalid messages');
    return {...data, messages:inject(data.messages)};
  }
  if (typeof data.input !== 'string' && !Array.isArray(data.input)) throw Error('Invalid input');
  const original = data.instructions ?? '';
  if (typeof original !== 'string') throw Error('Invalid instructions');
  const instructions = original === NANO || original.startsWith(NANO+'\n') ? original
    : NANO + (original ? '\n' + original : '');
  return {...data,instructions};
}

async function forwardResponse(response, mode, streaming, enforcing, credentials) {
  if (response.status !== 200 || !response.body) {
    await response.body?.cancel();
    return response.status >= 400 ? error(response.status,'Provider returned HTTP '+response.status) : error(502);
  }
  const type = response.headers.get('content-type')?.split(';')[0].trim().toLowerCase();
  if (streaming && type === 'text/event-stream') {
    return new Response(eventStream(response.body,mode), {
      headers:{...COMMON,'content-type':'text/event-stream; charset=utf-8',[HEADER]:'stream'}
    });
  }
  if (streaming || type !== 'application/json') {
    await response.body.cancel();
    return error(502);
  }
  const text = await readText(response.body,8*1024*1024);
  if (enforcing) {
    try {
      const report = release(decode(text),mode,credentials);
      return new Response(JSON.stringify(report), {
        headers:{...COMMON,'content-type':'application/json',[HEADER]:'enforced'}
      });
    } catch { return error(502,REPLY_ERROR); }
  }
  const data = JSON.parse(text);
  if (!Array.isArray(mode === 'chat' ? data.choices : data.output)) return error(502);
  return new Response(text, {headers:{...COMMON,'content-type':'application/json',[HEADER]:scanBody(data,mode)}});
}

function deadline(signal) {
  const controller = new AbortController();
  if (signal.aborted) controller.abort();
  else signal.addEventListener('abort', () => controller.abort(), {once:true});
  const timer = setTimeout(() => controller.abort(), 120000);
  timer?.unref?.();
  return {signal:controller.signal, stop:()=>clearTimeout(timer)};
}

export async function gateway(request, env, send = fetch) {
  const url = new URL(request.url);
  const mode = ROUTES.get(url.pathname);
  if (!mode || url.search) return error(404);
  if (request.method !== 'POST') return error(405);
  const policy = env.XP_MODE === undefined ? 'flag' : env.XP_MODE;
  if (!['flag','enforce'].includes(policy)) return error(503);
  const enforcing = policy === 'enforce';
  let endpoint;
  try { endpoint = target(env,mode); } catch { return error(503); }
  if (!authorized(request.headers.get('authorization'),env.XP_TOKEN)) return error(401);
  if (limited()) return error(429);
  if (!/^application\/json(\s*;|$)/i.test(request.headers.get('content-type') || '')) return error(415);
  if (Number(request.headers.get('content-length')) > 1048576) return error(413);
  let data;
  try {
    const text = await readText(request.body,1048576);
    data = prepare(enforcing ? decode(text) : JSON.parse(text),mode);
    const reason = enforcing && requestError(data,mode);
    if (reason) return error(400,reason);
  }
  catch (reason) { return error(reason instanceof SizeLimit ? 413 : 400); }
  const headers = {'content-type':'application/json','accept-encoding':'identity'};
  if (env.XP_API_KEY) headers.authorization = 'Bearer '+env.XP_API_KEY;
  const timeout = deadline(request.signal);
  try {
    const response = await send(endpoint.toString(),{
      method:'POST',headers,body:JSON.stringify(data),redirect:'manual',signal:timeout.signal
    });
    return await forwardResponse(response,mode,data.stream === true,enforcing,[env.XP_TOKEN,env.XP_API_KEY]);
  } catch {
    return error(timeout.signal.aborted ? 504 : 502);
  } finally {
    timeout.stop();
  }
}
