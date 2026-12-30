/** Optional offline smoke test. Resolve the SDK from the caller's test directory. */
import { strict as assert } from 'node:assert';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import { test } from 'node:test';
import { middleware } from '../adapters/vercel-ai-sdk/index.mjs';
import { NANO, filterOutput } from '../packages/npm/index.mjs';

const resolve = createRequire(process.cwd() + '/package.json').resolve;
const { wrapLanguageModel } = await import(pathToFileURL(resolve('ai')));
const raw = 'Happy to help! Counted 5.';
const prompt = [{ role: 'user', content: [{ type: 'text', text: 'Add 2 and 3.' }] }];
const model = {
  specificationVersion: 'v4', provider: 'local', modelId: 'fixture', supportedUrls: {},
  async doGenerate({ prompt }) {
    assert.equal(prompt[0].content, NANO);
    return { content: [{ type: 'text', text: raw }], warnings: [] };
  },
  async doStream({ prompt }) {
    assert.equal(prompt[0].content, NANO);
    const parts = [
      { type: 'text-start', id: 'a' },
      { type: 'text-delta', id: 'a', delta: raw.slice(0, 6) },
      { type: 'text-delta', id: 'a', delta: raw.slice(6) },
      { type: 'text-end', id: 'a' },
    ];
    return { stream: new ReadableStream({
      start(controller) {
        for (const part of parts) controller.enqueue(part);
        controller.close();
      },
    }) };
  }
};

test('AI SDK wrapLanguageModel applies the middleware to both paths', async () => {
  const wrapped = wrapLanguageModel({ model, middleware });
  const generated = await wrapped.doGenerate({ prompt });
  assert.equal(generated.content[0].text, filterOutput(raw));
  const { stream } = await wrapped.doStream({ prompt });
  let text = '';
  for await (const part of stream) if (part.type === 'text-delta') text += part.delta;
  assert.equal(text, filterOutput(raw));
});
