import { boundedReport } from '../product.mjs';

export function telegramMessage(chatId, text) {
  if (!Number.isSafeInteger(chatId) || chatId === 0) throw new TypeError('Invalid Telegram chat ID');
  return {chat_id: chatId, text: boundedReport(text, 4096), link_preview_options: {is_disabled: true}};
}
