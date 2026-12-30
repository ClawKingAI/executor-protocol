# Executor Protocol for JavaScript

Run this from a checkout with Node 20 or newer. In installed client code the module name is `executor-protocol`.

```js
import { inject, lint, filterOutput, parseReport } from './index.mjs';
const messages = inject([{role:'user',content:'Count the records.'}]);
const text = 'Done: Read the log\nResult: 3 records in run 42\nBlocked: None\nNeeded: None';
console.log(messages.length, lint(text), parseReport(filterOutput(text)));
```

No external requests. The pattern checks cover eight languages. The small statistical classifier covers English. The output filter replaces flagged text with a blocked report. Preserve original evidence separately. A clean report proves neither authorization nor execution. See the [specification](https://github.com/ClawKingAI/executor-protocol/blob/main/SPEC.md).
