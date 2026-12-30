import assert from 'node:assert/strict';
import { middleware } from './index.mjs';
import { NANO } from '../../packages/npm/index.mjs';

const params = { prompt: [{ role: 'user', content: [{ type: 'text', text: '2 3' }] }] };
const { prompt } = await middleware.transformParams({ params });
assert.equal(prompt[0].content, NANO);
const total = prompt[1].content[0].text.split(' ').map(Number).reduce((a, b) => a + b);
const text = 'Done: Added 2 and 3\nResult: 2 + 3 = ' + total + '\nBlocked: None\nNeeded: None';
const result = await middleware.wrapGenerate({
  doGenerate: async () => ({ content: [{ type: 'text', text }] })
});
console.log(result.content[0].text);
