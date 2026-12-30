import { boundedReport } from '../product.mjs';

// Call control can terminate even when no valid report has arrived.
export function callScript(text, {stop = false} = {}) {
  if (stop) return '<Response><Hangup/></Response>';
  const escaped = boundedReport(text, 2000)
    .replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;')
    .replaceAll('\n', '. ');
  return '<Response><Say>Automated AI report. ' + escaped + '</Say></Response>';
}
