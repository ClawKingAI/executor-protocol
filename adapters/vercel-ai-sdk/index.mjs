/** LanguageModelV4 middleware for Vercel AI SDK 7. */
import { inject, parseReport, report, filterOutput } from '../../packages/npm/index.mjs';

function checkedText(text) {
  const value = filterOutput(text);
  try {
    parseReport(value);
    return value;
  } catch {
    return report('None', 'Unverified', 'Invalid four-line report', 'None');
  }
}

// Check the same joined text that a consumer would display. Preserve tool data.
function checked(parts, type, field) {
  const text = parts.filter(part => part.type === type);
  if (!text.length) return parts;
  if (text.some(part => typeof part[field] !== 'string')) {
    throw new TypeError('Expected text parts');
  }
  const original = text.map(part => part[field]).join('');
  const filtered = original ? checkedText(original) : original;
  if (filtered === original) return parts;
  const first = parts.findIndex(part => part.type === type);
  return parts.flatMap((part, i) => {
    if (part.type !== type) return [part];
    return i === first ? [{ ...part, [field]: filtered }] : [];
  });
}

function checkedStream() {
  // Buffer one generation so separate text blocks cannot hide a split phrase.
  const parts = [];
  const open = new Set();
  let size = 0;
  return new TransformStream({
    transform(part) {
      if (part.type === 'text-start') {
        if (open.has(part.id)) throw new Error('Duplicate text start');
        open.add(part.id);
      }
      if (part.type === 'text-delta' || part.type === 'text-end') {
        if (!open.has(part.id)) throw new Error('Missing text start');
        if (part.type === 'text-delta') size += part.delta.length;
        else open.delete(part.id);
      }
      if (size > 1_048_576 || parts.length >= 8192) throw new Error('Stream limit exceeded');
      parts.push(part);
    },
    flush(controller) {
      if (open.size) throw new Error('Stream contains unterminated text');
      for (const part of checked(parts, 'text-delta', 'delta')) controller.enqueue(part);
    },
  });
}

export const middleware = {
  specificationVersion: 'v4',
  async transformParams({ params }) {
    return { ...params, prompt: inject(params.prompt) };
  },
  async wrapGenerate({ doGenerate }) {
    const result = await doGenerate();
    return { ...result, content: checked(result.content, 'text', 'text') };
  },
  async wrapStream({ doStream }) {
    const result = await doStream();
    return { ...result, stream: result.stream.pipeThrough(checkedStream()) };
  },
};
