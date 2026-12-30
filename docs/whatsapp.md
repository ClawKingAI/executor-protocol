# WhatsApp

Call `whatsAppMessage(recipient, report)` with a trusted number beginning with a plus sign and country code. The returned [Cloud API text message](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/text-messages) contains the international digits, a single-recipient destination and a plain text body with previews disabled. The limit is 4,096 units. WhatsApp can still make URLs clickable.

Use this object only where a free-form reply is permitted. Check recipient authorization and current conversation eligibility before sending. If an approved template is required, stop this path. A free-form model reply cannot establish template approval. Match the provider message ID with a delivery status event before reporting delivery.

Run `node adapters/whatsapp/example.mjs` and `node --test tests/products.test.mjs`. These commands construct and check the object offline. See [delivery checks](product-checks.md).
