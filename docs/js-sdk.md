# JavaScript for websites and web apps

The software development kit (SDK) supplies request rules and a local language check. Use the browser module in a site that serves `adapters/` and `packages/npm/` together, or include it through the app's build tool.

```js
import {prepare, render} from './adapters/js-sdk/index.mjs';

export async function display(command, run, element) {
  element.textContent = '';
  const reply = await run(prepare(command));
  render(element, reply);
}
```

Supply a dedicated text element, such as a `pre`, and a trusted function that returns the complete report. Keep credentials and approval checks on the server. Never send privileged system messages to a model solely because they came from the browser. Reconstruct trusted instructions at the server boundary.

The renderer empties stale output and writes only accepted [plain text](https://developer.mozilla.org/en-US/docs/Web/API/Node/textContent). Catch failures at the call site and show an error state. Never fall back to displaying the rejected model text. Keep the original evidence in an authorized system.

Run `node adapters/js-sdk/example.mjs` and `node --test tests/products.test.mjs` from the repository root. The example uses a text property on a local object. See [product checks](product-checks.md) for limits.
