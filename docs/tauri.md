# Tauri desktop apps

Tauri lets a page call a Rust function by name. The adapter always calls [one registered command](https://v2.tauri.app/develop/calling-rust/), `executor_report`, with a `messages` array of role and content strings. It expects the complete report string in return.

```js
import {invoke} from '@tauri-apps/api/core';
import {requestReport} from './adapters/tauri/index.mjs';

export async function getReport(command) {
  return requestReport(invoke, command);
}
```

Register the command in the Rust host. Restrict it to the intended app window. Authenticate the request, construct trusted system rules there and keep secrets in the host. The returned string is checked before display. On an exception, clear any previous result and show the mechanical cause. See [product checks](product-checks.md).

Run `node adapters/tauri/example.mjs` and `node --test tests/products.test.mjs`. The local command double checks the calling contract without a native window or model.
