import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { middleware } from '../adapters/vercel-ai-sdk/index.mjs';
import { NANO, filterOutput, lint } from '../packages/npm/index.mjs';

const raw = 'Happy to help! Checked 5 files.';
const safe = 'Done: Added 2 and 3\nResult: 2 + 3 = 5\nBlocked: None\nNeeded: None';
const tool = { type: 'tool-call', input: raw, toolCallId: 't', toolName: 'inspect' };

test('Vercel AI SDK injects once, retaining caller settings and provider options', async () => {
  const system = { role: 'system', content: 'Keep dates', providerOptions: { a: {} } };
  const user = { role: 'user', content: [{ type: 'text', text: 'Count' }] };
  const params = { prompt: [system, user], maxOutputTokens: 80 };
  const first = await middleware.transformParams({ params });
  const second = await middleware.transformParams({ params: first });
  assert.deepEqual(first, second);
  assert.equal(system.content, 'Keep dates');
  assert.ok(first.prompt[0].content.includes(NANO));
  assert.ok(first.prompt[0].content.includes('Keep dates'));
  assert.deepEqual(first.prompt[0].providerOptions, { a: {} });
  assert.deepEqual(first.prompt[1], user);
  assert.equal(first.maxOutputTokens, 80);
  const only = await middleware.transformParams({ params: { prompt: [user] } });
  assert.deepEqual(only.prompt, [{ role: 'system', content: NANO }, user]);
});

test('Vercel AI SDK filters generated text across parts and preserves tools', async () => {
  const content = [{ type: 'text', text: raw.slice(0, 7) }, { type: 'text', text: raw.slice(7) }, tool];
  const result = await middleware.wrapGenerate({ doGenerate: async () => ({ content, usage: 10 }) });
  const text = result.content.filter(p => p.type === 'text').map(p => p.text).join('');
  assert.equal(text, filterOutput(raw));
  assert.deepEqual(lint(text), []);
  assert.equal(result.usage, 10);
  assert.deepEqual(result.content.at(-1), tool);
  assert.equal(content[0].text, 'Happy t');
  const valid = { content: [{ type: 'text', text: safe }, tool] };
  assert.deepEqual(await middleware.wrapGenerate({ doGenerate: async () => valid }), valid);
});

async function streamOf(parts) {
  const stream = new ReadableStream({
    start(controller) {
      for (const part of parts) controller.enqueue(part);
      controller.close();
    }
  });
  const result = await middleware.wrapStream({ doStream: async () => ({ stream, flags: 7 }) });
  assert.equal(result.flags, 7);
  const output = [];
  for await (const part of result.stream) output.push(part);
  return output;
}

test('Vercel AI SDK filters split text deltas without corrupting control events', async () => {
  const parts = [{ type: 'text-start', id: 'a' }, { type: 'text-delta', id: 'a', delta: 'Happy ' },
    { type: 'text-delta', id: 'a', delta: raw.slice(6) }, { type: 'text-end', id: 'a' },
    tool, { type: 'finish', usage: 10 }];
  const out = await streamOf(parts);
  assert.deepEqual(out.map(p => p.type), ['text-start', 'text-delta', 'text-end', 'tool-call', 'finish']);
  assert.equal(out[1].delta, filterOutput(raw));
  assert.deepEqual(out.slice(-2), parts.slice(-2));
  await assert.rejects(streamOf(parts.slice(0, 3)), /unterminated/);
  await assert.rejects(streamOf([parts[1]]), /start/);
  await assert.rejects(streamOf([parts[0], { ...parts[1], delta: 'x'.repeat(1_100_000) }]), /limit/);
});

test('Vercel offline example emits a four-line report', () => {
  const file = fileURLToPath(new URL('../adapters/vercel-ai-sdk/example.mjs', import.meta.url));
  assert.equal(execFileSync(process.execPath, [file], { encoding: 'utf8' }).trim(), safe);
});

test('Vercel AI SDK withholds a malformed final report and handles tool-only responses', async () => {
  const malformed = { content: [{ type: 'text', text: 'Plain answer' }] };
  const output = await middleware.wrapGenerate({ doGenerate: async () => malformed });
  assert.match(output.content[0].text, /Blocked: Invalid four-line report/);
  const action = { content: [tool] };
  assert.deepEqual(await middleware.wrapGenerate({ doGenerate: async () => action }), action);
  const prefixed = { prompt: [{ role: 'system', content: NANO + '\nKeep dates' }] };
  assert.deepEqual(await middleware.transformParams({ params: prefixed }), prefixed);
});

test('Vercel AI SDK rejects invalid text fields and duplicated stream starts', async () => {
  const bad = { content: [{ type: 'text', text: 15 }] };
  await assert.rejects(middleware.wrapGenerate({ doGenerate: async () => bad }), /Expected text/);
  const begin = { type: 'text-start', id: 'a' };
  await assert.rejects(streamOf([begin, begin]), /Duplicate/);
  await assert.rejects(streamOf([begin, { type: 'text-delta', id: 'a', delta: 15 },
                                { type: 'text-end', id: 'a' }]), /Expected text/);
  const clean = [begin, { type: 'text-delta', id: 'a', delta: safe }, { type: 'text-end', id: 'a' }];
  assert.deepEqual(await streamOf(clean), clean);
});
