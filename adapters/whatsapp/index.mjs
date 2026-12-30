import { boundedReport, phone } from '../product.mjs';

export function whatsAppMessage(recipient, text) {
  return {
    messaging_product: 'whatsapp', recipient_type: 'individual',
    to: phone(recipient).slice(1), type: 'text',
    text: {body: boundedReport(text, 4096), preview_url: false}
  };
}
