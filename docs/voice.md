# Voice agents and call scripts

Text-to-speech (TTS) converts words to audio. `callScript(report)` prepares a [Twilio Say](https://www.twilio.com/docs/voice/twiml/say) response in TwiML, Twilio's text format for call instructions. The example creates text only.

1. Identify the service and disclose automation before collecting information. The report preamble also identifies AI. Supply any necessary consent or recording notices separately.
2. Wait for a complete report and verify the evidence and listener's authority. Use concise sentences. Read the four labels in order. Use speakable references and preserve numbers, units, errors and uncertainty. Exclude confidential fields and secrets.
3. Never invent a personal relationship, claim an emotional state, plead for more time or promise a transfer before the phone system confirms one. A blocked step gets a mechanical cause and a specific need.
4. Route cancellation outside the model. `callScript('', {stop: true})` returns [Hangup](https://www.twilio.com/docs/voice/twiml/hangup) before the language check. Interrupt active playback in the call controller. Preparing the next response alone cannot interrupt audio already playing.

The adapter limits input to 2,000 units, escapes speech markup and separates lines with pauses in punctuation. Test pronunciation and interruptions in the chosen telephone system before use. See [delivery checks](product-checks.md).

Run `node adapters/voice/example.mjs` and `node --test tests/products.test.mjs`. No call, recording or audio generation occurs.
