# Telegram

Call `telegramMessage(chatId, report)` using the numeric chat identifier from a verified inbound update. Submit the resulting object to the bot's [sendMessage method](https://core.telegram.org/bots/api#sendmessage) on the server. Keep the bot token out of logs, including request URLs.

The adapter accepts a nonzero integer within JavaScript's exact range. It disables link previews, omits rich-text parsing and rejects reports above 4,096 units. Check the success flag, returned chat identifier and message identifier before recording a sent message. A positive send receipt cannot establish readership.

Run `node adapters/telegram/example.mjs` and `node --test tests/products.test.mjs`. Both run without sending. See [delivery checks](product-checks.md).
