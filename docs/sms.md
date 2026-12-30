# SMS text messages

Call `smsMessage(recipient, sender, report)` with approved international numbers beginning with a plus sign. The returned `URLSearchParams` object represents form fields for the [Twilio Messages resource](https://www.twilio.com/docs/messaging/api/message-resource). Submit it as an encoded form through the authorized server.

Check consent, stop requests and the sending budget before any delivery attempt. The adapter rejects reports longer than 1,600 units. Shorter text can still incur multiple segment charges depending on the characters used. Compute the actual segment count and cost before sending. Keep the provider message ID and check the final status before claiming delivery.

Run `node adapters/sms/example.mjs` and `node --test tests/products.test.mjs`. Both run locally and incur no messaging charges. See [delivery checks](product-checks.md).
