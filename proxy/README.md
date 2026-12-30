# Gateway contract

A gateway sits between an application and a provider. These four implementations add the [nano rules](../rules/nano.md) to each supported request and flag persona language in the reply. They make one provider request, with no separate model call for classification.

- Run [Node](../docs/node-proxy.md) or [Python](../docs/python-proxy.md) on the same computer as the calling app.
- Use the [Cloudflare Worker](../docs/cloudflare-worker.md) or [Vercel Edge function](../docs/vercel-edge.md) for a hosted handler. Configure authentication, rate limits and spending controls at the deployment boundary.

## Enforce a report before release

Set `XP_MODE=enforce` on the server. The client cannot switch modes. The gateway withholds the provider response until one complete assistant report passes the [four-line format](../schema/report.schema.json) and the language checks. It returns the report inside a fresh, minimal JSON object with the header `X-Executor-Protocol: enforced`. It drops provider metadata, reasoning text, usage and identifiers. A client that requires those fields needs a separate integration.

Start a local Python listener from the repository root. This example uses an existing Ollama server at port 11434 and an already installed model.

```sh
export XP_MODE=enforce XP_UPSTREAM=http://127.0.0.1:11434/v1 XP_PORT=8787
export XP_TOKEN="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
unset XP_API_KEY
PYTHONPATH=packages/pypi:. python3 -m proxy.server &
XP_PID=$!
```

For Node, replace the Python listener line with `node proxy/node.mjs &`. Run this check from the same shell after the listener starts. The client reads the token from the environment and rejects any response without the enforcement header.

```sh
python3 - <<'PY'
import http.client, json, os
client = http.client.HTTPConnection("127.0.0.1", int(os.environ["XP_PORT"]), timeout=60)
payload = {
    "model": "qwen3.5:9b", "temperature": 0, "stream": False,
    "max_tokens": 64, "reasoning_effort": "none",
    "messages": [{"role": "user", "content": "Calculate 3 + 4. Use short fields."}]
}
headers = {"Content-Type": "application/json", "Authorization": "Bearer " + os.environ["XP_TOKEN"]}
client.request("POST", "/v1/chat/completions", json.dumps(payload), headers)
reply = client.getresponse()
if reply.status != 200 or reply.getheader("X-Executor-Protocol") != "enforced":
    raise SystemExit(f"Withheld. HTTP {reply.status}")
print(json.loads(reply.read())["choices"][0]["message"]["content"])
client.close()
PY
```

Leave the listener running for trusted local clients. Stop this shell's test listener with `kill "$XP_PID"` when finished. Keep all gateway credentials in a trusted process.

| Condition | Result |
| --- | --- |
| Streaming, tool requests, multiple candidates or unsupported options | HTTP 400 before provider contact. Send a model name plus plain text in `messages` or `input`. |
| Chat Completions | Require one assistant message at index zero with `finish_reason: stop` and a single text string. |
| Responses | Require a completed response containing one completed assistant message with exactly one `output_text` part. |
| Duplicate JSON keys, malformed data, blocked language, wrong format, tool output, refusal or incomplete generation | Withhold the provider body. A rejected model reply returns HTTP 502 with a fixed error. |
| Unknown server mode | Python rejects startup. The JavaScript handlers return HTTP 503 without dispatch. |

Enforcement rejects a literal copy of the configured gateway or provider credential in decoded report text. It cannot detect arbitrary private data, rewritten fragments or encoded copies. Keep secrets out of model input. Advisory mode passes through the provider data and must only feed a trusted consumer.

The checks enforce language and structure. They cannot establish factual accuracy, verify evidence or authorize actions. The calling application must check the evidence and obtain human approval for irreversible actions. Keep rejected output out of displays, speech and tools. Never retry a rejection through an unguarded route.

## Requests

Set these server values outside the source tree.

| Setting | Meaning |
| --- | --- |
| `XP_UPSTREAM` | Fixed provider base including the version path, for example `http://127.0.0.1:11434/v1`. Use HTTPS away from loopback. Exclude usernames, passwords, queries and fragments. |
| `XP_TOKEN` | Gateway credential. Use at least 32 random bytes encoded as hexadecimal. Accepted form is 16–512 visible ASCII characters without spaces. |
| `XP_API_KEY` | Separate provider credential. Omit for local providers without authentication. |
| `XP_MODE` | Omit or set `flag` for advisory streaming. Use `enforce` to release only a checked report. |
| `XP_PORT` | Local listener port. Default is `8787`. |

The app sends `Authorization: Bearer` followed by a space and the gateway token. Send `Content-Type: application/json`. The proxy builds a separate request with the configured provider credential. Cookies, client credentials, provider-selection headers and redirects do not pass through.

| POST route | What changes | What gets checked |
| --- | --- | --- |
| `/v1/chat/completions` | Add nano to the message list, preserving the original instructions. | Text and refusal fields per choice. |
| `/v1/responses` | Prefix the instructions field with nano. Requires a string or list in `input`. | Output text and refusals grouped separately for each message, ordered by content index. |

Vercel prefixes these routes with `/api`. The provider must accept the relevant OpenAI request shape and a bearer key or no authentication. Model names and supported options vary by provider. Requests for other paths and query strings are rejected. Separate APIs, audio, images, hidden reasoning, tool arguments and tool results require their own checks.

## Reading advisory flags

For a single JSON reply, inspect the `X-Executor-Protocol` header. A value of `flagged` marks a match, `clear` means the inspected strings produced no matches and `uninspected` means there was no recognized text. The provider's JSON text is preserved.

For streaming, the header is `stream`. Server-sent events are text records separated by blank lines. A comment beginning with `: xp-flag ` identifies the first match on each channel. For example, `: xp-flag 0.content` marks the content for choice zero. `: xp-flag 2.0.text` marks text from the third output's first content part. The comment precedes the record that completed the match. The original data lines, tool arguments, usage and completion markers remain intact. Line endings are normalized to line feeds.

On the Responses route, the scanner joins parts of the same type in their original index order. It never joins different messages or mixes refusals with ordinary text. It checks the assembled output again when the provider sends a final snapshot. The flag identifies the part that triggered detection, or the last part of the group for a snapshot. Only the first match for each message and type produces a flag.

Many client libraries discard event comments. Read the raw stream to consume flags. A client can already have displayed earlier text before a split phrase completes. To withhold unaccepted text, set `XP_MODE=enforce` and disable streaming. A stream flag is advisory. It does not authorize a tool call. The scanner retains the last 256 text units per chat channel, or the first and last 256 units per Responses part to handle out-of-order delivery. A text unit is a Unicode code point in Python or a UTF-16 code unit in JavaScript. A longer split expression may escape detection. Partial words and quoted phrases can produce false positives.

## Failures and bounds

Treat all data as provisional until the application checks each chat choice's finish reason plus `[DONE]`, or receives `response.completed` for Responses. Preserve and handle provider failure, incomplete and refusal states. The gateway emits an `xp_stream_error` error object when malformed or interrupted data reaches a writable stream. Network loss can prevent even that message from arriving. Discard incomplete output and reconcile any side effects before retrying.

The limits are 1 MiB per request, 8 MiB per reply, 262,144 text units per event and 256 chat channels or distinct Responses parts per stream. A MiB is 1,048,576 bytes. Each process or edge instance accepts up to 120 authenticated requests per 60-second window. Local listeners cap connections at 32. Python requires a single Content-Length and uses a 120-second upstream socket timeout. JavaScript uses a 120-second deadline through receipt of upstream headers for a stream or the complete body for a single reply. The Node listener closes idle sockets after 120 seconds. Platform time limits also apply.

A request can incur provider costs or activate hosted tools. Only expose the gateway to trusted applications. Set independent model, tool, usage and spending policies before serving other users. A shared token cannot distinguish individual operators. The proxy does not log content or credentials. Audit any logging at the host and provider separately.

## Reproduce timing

Run from the repository root.

```sh
node proxy/latency.mjs
PYTHONPATH=packages/pypi:. python3 -m proxy.latency
```

Each command warms up on 200 records, then measures 2,000 short text events. It verifies detection across two additional fragments. The median is the middle timing. The 95th percentile, labeled `p95`, bounds 95 percent of measured samples. The measurements include local decoding, event framing and linting. They exclude network transit, provider generation and hosting delays. No event waits for the full reply.

One local run on Apple silicon gave these timings for Chat Completions. Elapsed time can include scheduling delays.

| Runtime | Events | Median ms | p95 ms | Maximum ms |
| --- | ---: | ---: | ---: | ---: |
| Node 22.23.2 | 2,000 | 0.0062 | 0.0110 | 2.1836 |
| Python 3.14.7 | 2,000 | 0.0298 | 0.1708 | 22.8280 |

Both local listeners also returned a four-line answer with the correct sum for a simple arithmetic request to [Ollama's OpenAI interface](https://docs.ollama.com/api/openai-compatibility) using `qwen3.5:9b`. Each stream contained 30 JSON events, a stop reason and the terminal marker. Split-phrase detection was exercised separately using controlled provider replies. The edge handlers were exercised under Node with a temporary HTTP provider. Hosted behavior remains unmeasured.

## References

- [OpenAI Chat Completions request fields](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create)
- [OpenAI instructions and message roles](https://developers.openai.com/api/docs/guides/text/)
- [OpenAI streaming and terminal events](https://developers.openai.com/api/docs/guides/streaming-responses/)
- [Event streams and the comment syntax](https://html.spec.whatwg.org/multipage/server-sent-events.html#event-stream-interpretation)
