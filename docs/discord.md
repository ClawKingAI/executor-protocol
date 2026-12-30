# Discord

Call `discordMessage(report)` and pass the returned object as the body of [Create Message](https://docs.discord.com/developers/resources/message#create-message). Select the channel from a verified interaction outside the report. Send as the registered bot.

The adapter limits content to 2,000 units. The empty `allowed_mentions.parse` list prevents generated text from triggering mentions. Flag 4 suppresses embedded previews. Discord can still format text. Review links before authorizing delivery. Confirm the returned message identifier and destination in the original channel.

Run `node adapters/discord/example.mjs` and `node --test tests/products.test.mjs`. No credentials are required for these local checks. See [delivery checks](product-checks.md).
