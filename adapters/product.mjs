import { inject, lint, parseReport } from '../packages/npm/index.mjs';

const controls = /[\u0000-\u0009\u000b-\u001f\u007f-\u009f\u2028\u2029\u202a-\u202e\u2066-\u2069\ud800-\udfff\ufffe\uffff]/u;

export function prepare(command) {
  if (typeof command !== 'string' || !command.trim() || command.length > 65536 ||
      command.includes('\u0000')) throw new TypeError('Invalid command');
  return inject([{role: 'user', content: command}]);
}

// Reject the entire response so an edit cannot silently change evidence.
export function review(text) {
  if (typeof text !== 'string' || text.length > 16384) throw new TypeError('Invalid report length or type');
  const report = text.replaceAll('\r\n', '\n');
  parseReport(report);
  if (controls.test(report)) throw new Error('Invalid report characters');
  if (lint(report).length) throw new Error('Response rejected by language policy');
  return report.replace(/\n$/u, '');
}

export function boundedReport(text, limit) {
  const report = review(text);
  if (report.length > limit) throw new RangeError('Channel length limit exceeded');
  return report;
}

export function phone(value) {
  if (typeof value !== 'string' || !/^\+[1-9][0-9]{1,14}$/.test(value)) {
    throw new TypeError('Expected an international number starting with +');
  }
  return value;
}
