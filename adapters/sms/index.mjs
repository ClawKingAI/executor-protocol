import { boundedReport, phone } from '../product.mjs';

export function smsMessage(recipient, sender, text) {
  return new URLSearchParams({To: phone(recipient), From: phone(sender), Body: boundedReport(text, 1600)});
}
