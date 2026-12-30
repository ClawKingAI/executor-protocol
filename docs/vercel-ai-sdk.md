# Vercel AI SDK

The [language model middleware](../adapters/vercel-ai-sdk/index.mjs) wraps an AI SDK 7 model using version 4 of the provider interface. It inserts the nano rules once, checks generated text and preserves tool data.

Run the [offline example](../adapters/vercel-ai-sdk/example.mjs) from the repository root.

```sh
node adapters/vercel-ai-sdk/example.mjs
```

Use the wrapped model in the application's existing generation or streaming call.

```js
import { wrapLanguageModel } from 'ai';
import { middleware } from './adapters/vercel-ai-sdk/index.mjs';

export function withProtocol(model) {
  return wrapLanguageModel({ model, middleware });
}
```

The stream wrapper holds one generation until the stream closes. It checks the combined visible text across fragments and emits a blocked report if checks fail. This adds time before the first visible token. The limits are 8,192 events and 1,048,576 JavaScript text units. A malformed or oversized stream raises an error. Limit incoming tool data separately and authorize actions in the host.

[Contract tests](../tests/frameworks.test.mjs) cover both paths, split phrases and missing stream markers. The [installed framework test](framework-checks.md) uses AI SDK 7.1.23 with a local provider. See [Vercel's middleware interface](https://ai-sdk.dev/docs/ai-sdk-core/middleware).
