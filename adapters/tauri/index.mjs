import { prepare, review } from '../product.mjs';

export async function requestReport(invoke, command) {
  const messages = prepare(command);
  const response = await invoke('executor_report', {messages});
  return review(response);
}
