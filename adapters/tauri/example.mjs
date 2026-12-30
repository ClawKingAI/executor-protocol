import { requestReport } from './index.mjs';
import { task, report } from '../product-example.mjs';

async function localCommand(name, {messages}) {
  if (name !== 'executor_report' || messages.at(-1).content !== task) throw new Error('Call mismatch');
  return report;
}
console.log(await requestReport(localCommand, task));
