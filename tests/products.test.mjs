import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { NANO } from '../packages/npm/index.mjs';
import { prepare, review, render } from '../adapters/js-sdk/index.mjs';
import { createUseReport } from '../adapters/react/index.mjs';
import { exposeReports } from '../adapters/electron/index.mjs';
import { requestReport } from '../adapters/tauri/index.mjs';
import { callScript } from '../adapters/voice/index.mjs';
import { slackMessage } from '../adapters/slack/index.mjs';
import { discordMessage } from '../adapters/discord/index.mjs';
import { telegramMessage } from '../adapters/telegram/index.mjs';
import { whatsAppMessage } from '../adapters/whatsapp/index.mjs';
import { smsMessage } from '../adapters/sms/index.mjs';

const task = 'Sum 2 and 3.';
const clean = 'Done: Added two integers\nResult: 2 + 3 = 5\nBlocked: None\nNeeded: None';
const unsafe = clean.replace('Added', 'Happy to help! Added');
const phone = '+12025550123';
const origin = '+12025550124';
const root = fileURLToPath(new URL('..', import.meta.url));

test('JavaScript SDK validates the command and refuses malformed output', () => {
  assert.deepEqual(prepare(task), [
    {role: 'system', content: NANO}, {role: 'user', content: task}
  ]);
  for (const input of [undefined, 23, '', ' ', '\u0000', 'x'.repeat(65537)]) {
    assert.throws(() => prepare(input));
  }
  for (const response of [null, unsafe, 'ok', clean + '\nNeeded: retry', clean.repeat(500), clean + ' ', clean + '\n\n',
    clean.replace('Done:', 'Result:'), clean.replace('Result:', 'Result:\u2028'),
    clean.replace('Blocked: None', 'Blocked:  '), clean.replace('5', '5\u0000'),
    clean.replace('5', '5\u202e')]) {
    assert.throws(() => review(response));
  }
  assert.equal(review(clean + '\n'), clean);
  assert.equal(review(clean.replaceAll('\n', '\r\n')), clean);
});

test('web rendering uses text only and clears stale output on rejection', () => {
  const surface = { textContent: '', innerHTML: 'unchanged' };
  const markup = clean.replace('5', '<b>5</b>');
  render(surface, markup);
  assert.equal(surface.textContent, markup);
  assert.equal(surface.innerHTML, 'unchanged');
  assert.throws(() => render(surface, unsafe), /policy/);
  assert.equal(surface.textContent, '');
});

test('React hook memoizes by complete string and returns no rejected text', () => {
  const useReport = createUseReport((read, [text]) => {
    assert.ok([clean, unsafe, ''].includes(text));
    return read();
  });
  assert.deepEqual(useReport(clean), {text: clean, error: null});
  assert.deepEqual(useReport(unsafe), {text: null, error: 'Response rejected by language policy'});
  assert.throws(() => createUseReport(null), /useMemo/);
});

test('Electron exposes only scoped methods through an isolated bridge', () => {
  const bridge = {exposeInMainWorld(name, methods) {
    assert.equal(name, 'executorProtocol');
    assert.deepEqual(Object.keys(methods), ['prepare', 'review']);
    assert.equal(methods.prepare(task)[0].content, NANO);
    assert.equal(methods.review(clean), clean);
    assert.throws(() => methods.review(unsafe), /policy/);
  }};
  exposeReports(bridge);
  assert.throws(() => exposeReports(null));
});

test('Tauri always invokes the bound command and validates the full reply', async () => {
  const reply = await requestReport(async (name, {messages}) => {
    assert.equal(name, 'executor_report');
    assert.deepEqual(messages, prepare(task));
    return clean;
  }, task);
  assert.equal(reply, clean);
  await assert.rejects(requestReport(async () => unsafe, task), /policy/);
  await assert.rejects(requestReport(null, task));
  await assert.rejects(requestReport(() => { throw Error('offline'); }, task), /offline/);
});

test('voice announces automation, escapes speech markup and respects a stop', () => {
  const xml = callScript(clean.replace('5', '5 < 6 & 7 > 5'));
  assert.match(xml, /^<Response><Say>Automated AI report[.]/);
  assert.ok(xml.includes('5 &lt; 6 &amp; 7 &gt; 5'));
  assert.equal(callScript(unsafe, {stop: true}), '<Response><Hangup/></Response>');
  assert.equal(callScript(clean, {stop: true}), '<Response><Hangup/></Response>');
});

test('Slack posts plain text with previews disabled and rejects channel overrides', () => {
  const message = slackMessage('C12345678', clean);
  assert.equal(message.text, clean);
  assert.equal(message.channel, 'C12345678');
  assert.equal(message.mrkdwn, false);
  assert.equal(message.unfurl_links, false);
  assert.equal(message.unfurl_media, false);
  assert.throws(() => slackMessage('../another', clean));
  assert.throws(() => slackMessage('C12345678', clean.replace('5', '<!here>')));
});

test('Discord suppresses mentions and embeds', () => {
  const message = discordMessage(clean);
  assert.deepEqual(message, {content: clean, allowed_mentions: {parse: [], replied_user: false}, flags: 4});
});

test('Telegram validates chat ID and disables link previews', () => {
  assert.deepEqual(telegramMessage(-12345678, clean), {
    chat_id: -12345678, text: clean, link_preview_options: {is_disabled:true}
  });
  for (const id of ['@public', 0, 2.5, Number.MAX_SAFE_INTEGER + 1]) {
    assert.throws(() => telegramMessage(id, clean));
  }
});

test('WhatsApp uses international digits and a text body with no preview', () => {
  assert.deepEqual(whatsAppMessage(phone, clean), {
    messaging_product:'whatsapp', recipient_type:'individual', to:'12025550123',
    type:'text', text:{body:clean, preview_url:false}
  });
  assert.throws(() => whatsAppMessage('unknown', clean));
});

test('SMS form preserves evidence including literal plus and ampersand', () => {
  const body = clean.replace('5', '5 & 5');
  assert.deepEqual(Object.fromEntries(smsMessage(phone, origin, body)), {
    To: phone, From: origin, Body: body
  });
  assert.throws(() => smsMessage(phone, 'sender', clean));
  assert.throws(() => smsMessage(12025550123, origin, clean));
});

const builders = {
  voice: callScript,
  slack: text => slackMessage('C12345678', text),
  discord: discordMessage,
  telegram: text => telegramMessage(12345678, text),
  whatsapp: text => whatsAppMessage(phone, text),
  sms: text => smsMessage(phone, origin, text)
};

for (const [channel, build] of Object.entries(builders)) {
  test(channel + ' blocks unsafe, incomplete or oversized reports before output', () => {
    assert.throws(() => build(unsafe), /policy/);
    assert.throws(() => build('Done: pending'));
    assert.throws(() => build(clean.replace('5', '5'.repeat(5000))), /length/);
    assert.throws(() => build(clean.replace('5', 'I have a soul')), /policy/);
  });
}

for (const name of ['js-sdk', 'react', 'electron', 'tauri', ...Object.keys(builders)]) {
  test(name + ' example and guide are present and example runs offline', () => {
    const out = execFileSync(process.execPath, ['adapters/' + name + '/example.mjs'],
      {cwd: root, encoding: 'utf8'});
    assert.ok(out.includes('5'));
    assert.ok(readFileSync(root + '/docs/' + name + '.md','utf8').includes('example.mjs'));
  });
}
