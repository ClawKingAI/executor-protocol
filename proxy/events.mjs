// Scan only assistant text. Never re-serialize a provider's payload.
import {lint} from '../packages/npm/index.mjs';

const MAX_EVENT = 262144;
const MAX_RESPONSE = 8 * 1024 * 1024;
const WINDOW = 256;

function index(value) {
  if (!Number.isSafeInteger(value) || value < 0) throw Error('Invalid output index');
  return value;
}

function* chatParts(data, streaming) {
  for (const [i, choice] of (data.choices ?? []).entries()) {
    const message = streaming ? choice.delta : choice.message;
    const key = index(choice.index ?? i);
    for (const field of ['content', 'refusal']) {
      const text = message?.[field];
      if (typeof text === 'string' && text) yield [key + '.' + field, text];
    }
  }
}

function* responseParts(data) {
  // Join only like parts of the same message, in array order.
  for (const [i, item] of (data.output ?? []).entries()) {
    if (item.type !== 'message') continue;
    const groups = new Map();
    for (const [j, part] of (item.content ?? []).entries()) {
      const field = part.type === 'output_text' ? 'text' : part.type === 'refusal' ? 'refusal' : null;
      if (!field || typeof part[field] !== 'string' || !part[field]) continue;
      if (!groups.has(field)) groups.set(field, {chunks:[],last:j});
      const group = groups.get(field);
      group.chunks.push(part[field]);
      group.last = j;
    }
    for (const [field, {chunks,last}] of groups) yield [[i,last,field], chunks.join('')];
  }
}

export function scanBody(data, mode) {
  const parts = mode === 'chat' ? chatParts(data, false) : responseParts(data);
  let inspected = false;
  for (const [, text] of parts) {
    if (lint(text).length) return 'flagged';
    inspected = true;
  }
  return inspected ? 'clear' : 'uninspected';
}

class Responses {
  constructor() {
    this.groups = new Map();
    this.alerted = new Set();
    this.count = 0;
  }

  check(i, j, field, text) {
    const channel = i+'.'+field;
    if (this.alerted.has(channel) || !lint(text).length) return '';
    if (this.alerted.size >= 256) throw Error('Too many text channels');
    this.alerted.add(channel);
    return ': xp-flag '+i+'.'+j+'.'+field+'\n';
  }

  append(i, j, field, text) {
    const channel = i+'.'+field;
    if (this.alerted.has(channel)) return '';
    if (!this.groups.has(channel)) this.groups.set(channel, new Map());
    const group = this.groups.get(channel);
    if (!group.has(j) && ++this.count > 256) throw Error('Too many content parts');
    const {head,tail} = group.get(j) ?? {head:'',tail:''};
    // Keep both edges so late deltas can bridge an earlier and a later part.
    let before = '', after = '';
    for (const k of [...group.keys()].sort((a,b)=>a-b)) {
      if (k < j) before = (before + group.get(k).tail).slice(-WINDOW);
      if (k > j) after = (after + group.get(k).head).slice(0,WINDOW);
      if (after.length === WINDOW) break;
    }
    group.set(j, {
      head:(head+text.slice(0,WINDOW)).slice(0,WINDOW),
      tail:(tail+text.slice(-WINDOW)).slice(-WINDOW)
    });
    return this.check(i,j,field,(before+tail).slice(-WINDOW)+text+after);
  }

  inspect(data) {
    if (['response.completed','response.incomplete','response.failed'].includes(data.type)) {
      // A final snapshot replaces the deltas. Never append their text twice.
      let flags = '';
      for (const [key, text] of responseParts(data.response ?? {})) flags += this.check(...key,text);
      return flags;
    }
    const field = data.type === 'response.output_text.delta' ? 'text'
      : data.type === 'response.refusal.delta' ? 'refusal' : null;
    if (!field || typeof data.delta !== 'string' || !data.delta) return '';
    return this.append(index(data.output_index ?? 0),index(data.content_index ?? 0),field,data.delta);
  }
}

export class Events {
  constructor(mode) {
    this.mode = mode;
    this.decoder = new TextDecoder('utf-8', {fatal:true});
    this.pending = '';
    this.afterCR = false;
    this.finished = false;
    this.bytes = 0;
    this.tails = new Map();
    this.responses = mode === 'responses' ? new Responses() : null;
  }

  flag(key, text) {
    if (this.tails.get(key) === null) return '';
    if (!this.tails.has(key) && this.tails.size >= 256) throw Error('Too many text channels');
    const combined = (this.tails.get(key) ?? '') + text;
    const flagged = lint(combined).length !== 0;
    this.tails.set(key, flagged ? null : combined.slice(-WINDOW));
    return flagged ? ': xp-flag ' + key + '\n' : '';
  }

  inspect(frame) {
    const values = frame.split('\n')
      .filter(line => line.startsWith('data:') || line === 'data')
      .map(line => line.slice(5).replace(/^ /, ''));
    if (!values.length) return '';
    const payload = values.join('\n');
    if (payload.trim() === '[DONE]') {
      if (this.mode === 'chat') this.finished = true;
      return '';
    }
    const data = JSON.parse(payload);
    if (!data || typeof data !== 'object' || Array.isArray(data)) throw Error('Expected a provider event object');
    if (data.error || data.type === 'error' || (this.mode === 'responses' &&
        ['response.completed','response.incomplete','response.failed'].includes(data.type))) {
      this.finished = true;
    }
    if (this.responses) return this.responses.inspect(data);
    let flags = '';
    for (const [key, text] of chatParts(data, true)) flags += this.flag(key, text);
    return flags;
  }

  push(bytes) {
    this.bytes += bytes.byteLength;
    if (this.bytes > MAX_RESPONSE) throw Error('Response too large');
    let text = this.decoder.decode(bytes, {stream:true});
    if (!text) return '';
    if (this.afterCR && text.startsWith('\n')) text = text.slice(1);
    this.afterCR = text.endsWith('\r');
    const frames = (this.pending + text.replace(/\r\n?/g, '\n')).split('\n\n');
    this.pending = frames.pop();
    if (this.pending.length > MAX_EVENT) throw Error('Event too large');
    return frames.map(frame => {
      if (frame.length > MAX_EVENT) throw Error('Event too large');
      return this.inspect(frame) + frame + '\n\n';
    }).join('');
  }

  finish() {
    this.decoder.decode();
    if (this.pending.trim() || !this.finished) throw Error('Incomplete event stream');
    return '';
  }
}

export function eventStream(source, mode) {
  const reader = source.getReader();
  const parser = new Events(mode);
  const encoder = new TextEncoder();
  let cancelled = false;
  return new ReadableStream({
    async pull(controller) {
      try {
        for (;;) {
          const {done,value} = await reader.read();
          if (cancelled) return;
          if (done) {
            parser.finish();
            controller.close();
            return;
          }
          const text = parser.push(value);
          if (text) {
            controller.enqueue(encoder.encode(text));
            return;
          }
        }
      } catch {
        if (cancelled) return;
        controller.enqueue(encoder.encode('data: {"error":{"type":"xp_stream_error","message":"Invalid or interrupted upstream stream"}}\n\n'));
        controller.close();
        await reader.cancel().catch(() => {});
      }
    },
    cancel(reason) { cancelled = true; return reader.cancel(reason); }
  });
}
