# Electron desktop apps

A preload script runs before the page opens. Bundle the adapter into that script and expose its two specific functions through Electron's [isolated bridge](https://www.electronjs.org/docs/latest/tutorial/context-isolation). The bridge makes selected functions available to the page.

```js
import {contextBridge} from 'electron';
import {exposeReports} from './adapters/electron/index.mjs';

exposeReports(contextBridge);
```

Keep context isolation and sandboxing enabled, and disable Node integration in the page. Bundle as needed for a sandboxed preload. The page calls `window.executorProtocol.prepare(command)` and `window.executorProtocol.review(reply)`. Write the reviewed return value to a text element. Never expose an unrestricted messaging channel. Verify privileged requests again in the trusted process. See [product checks](product-checks.md).

Run `node adapters/electron/example.mjs` and `node --test tests/products.test.mjs`. A local bridge checks the exposed functions. This check does not launch an Electron window.
