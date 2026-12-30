# Python gateway

A loopback listener accepts connections from applications on the same computer. The Python example uses two local sockets, checks that the upstream provider receives the rules, and checks that a split phrase triggers a flag without dropping the last event.

```sh
python3 adapters/python-proxy/example.py
PYTHONPATH=packages/pypi:. python3 -m unittest discover -s tests -p 'test_proxy.py' -v
```

Set the server variable `XP_MODE=enforce` to [hold each reply until it passes both checks](../proxy/README.md#enforce-a-report-before-release). In this mode, send a single text request with `stream: false` and no tools. The streaming example uses the default advisory mode.

## Run a listener

Run from the repository root with a local OpenAI-compatible provider already available at the chosen base.

```sh
export XP_UPSTREAM=http://127.0.0.1:11434/v1
export XP_TOKEN="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
unset XP_API_KEY
PYTHONPATH=packages/pypi:. python3 -m proxy.server
```

Supply the client with `http://127.0.0.1:8787/v1` and the value of `XP_TOKEN` as its API key. Set a separate server-side `XP_API_KEY` only for providers that require one. The client must send the byte count in `Content-Length`. Stop the server with Ctrl+C.

The [gateway contract](../proxy/README.md) explains limits and flags. This implementation uses [Python's HTTP server](https://docs.python.org/3/library/http.server.html), which provides basic security checks for local use. Keep it off the public internet. Closing a local socket cannot guarantee cancellation or reversal of an upstream operation.
