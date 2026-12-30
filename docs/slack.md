# Slack

Call `slackMessage(channel, report)` with the authorized conversation identifier from the authenticated event. Pass the returned object to [chat.postMessage](https://docs.slack.dev/reference/methods/chat.postMessage/) through the trusted Slack client. Keep the bot credential on the server.

The adapter accepts channel identifiers starting with C, D or G, caps text at Slack's recommended 4,000 units, disables formatting and previews, and rejects special mention syntax. Keep the bot identified as automated. Before reporting a successful post, check the response's success flag, channel and timestamp and confirm the stored message.

Run `node adapters/slack/example.mjs` and `node --test tests/products.test.mjs`. They prepare and inspect the message body locally. See [delivery checks](product-checks.md).
