#!/usr/bin/env node
import { once } from 'node:events';
import { failure, respond } from './protocol.mjs';

const maxBytes = 262144;
let state = 'new';
function handle(line) {
  if (!line) return failure(undefined, -32600, 'Message exceeds 262144 bytes');
  let message;
  try {
    message = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(line));
  } catch {
    return failure(undefined, -32700, 'Invalid JSON');
  }
  const reply = respond(message, state === 'ready');
  if (message?.method === 'initialize' && reply?.result) state = 'negotiated';
  if (state === 'negotiated' && message?.method === 'notifications/initialized' &&
      message.jsonrpc === '2.0' && message.id === undefined) state = 'ready';
  return reply;
}

// Keep only a bounded line in memory. Continue at the next line after malformed input.
async function* lines(input) {
  let parts = [];
  let size = 0;
  for await (const chunk of input) {
    let start = 0;
    while (start < chunk.length) {
      const end = chunk.indexOf(10, start);
      const part = chunk.subarray(start, end === -1 ? chunk.length : end);
      size += part.length;
      if (size <= maxBytes) parts.push(part);
      if (end === -1) break;
      if (size) yield size > maxBytes ? null : Buffer.concat(parts);
      parts = [];
      size = 0;
      start = end + 1;
    }
  }
  if (size) yield size > maxBytes ? null : Buffer.concat(parts);
}

for await (const line of lines(process.stdin)) {
  const response = handle(line);
  if (response && !process.stdout.write(JSON.stringify(response) + '\n'))
    await once(process.stdout, 'drain');
}
