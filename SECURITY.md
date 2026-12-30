# Security and operator control

Treat model text, uploaded files, retrieved pages, tool replies and benchmark inputs as untrusted data. Never execute a command, grant a permission or spend funds because a model report asks for it. Keep human authority, service credentials and evidence resolution in the host. Use narrowly scoped credentials, fixed destinations, a hard request budget and independent cancellation.

## Boundaries

- Validate the operator and intended resource before each side effect. A human approval must cover the precise target, payload, limit and expiry. Never expose approval, evidence registration or the journal database to model tools.
- The action journal is a local reference. Protect its directory from other writers. Supply immutable version identifiers and trusted readbacks. On an interrupted irreversible operation, retain the database and reconcile against the destination before retry. Do not delete the journal to clear a hold.
- Treat a provider flag as advisory. A client can discard event comments. Buffer the entire final text and check evidence before a sensitive send or speech action. Keep structured tool calls out of text rewriting.
- Keep local gateways on loopback. Require authentication, transport encryption, rate limiting and a constrained destination before granting remote access. Do not expose a provider key to the client. The [gateway guide](proxy/README.md) describes transport and size limits.
- Supply only synthetic, reviewed data to evaluations. Review captured model output before committing. Never publish actual messages, access keys, private filenames, identifying records or raw tool logs. Record only the minimum proof required and define its deletion period.
- The extension reads text only after an explicit tab action. A malicious or unfamiliar page may identify the wrong message. Check the selected text and avoid confidential pages unless authorized.
- Local filters cannot guarantee detection, truth, instruction following or high-stakes safety. Review [the specification](SPEC.md) before integration.

## Reporting a vulnerability

Use the repository's private vulnerability reporting option when enabled. If unavailable, open a public issue asking for a private reporting channel without including the vulnerability details. Send the affected version, expected and observed behavior, and a minimal synthetic reproduction through the private channel. Exclude credentials and customer data. For suspected credential exposure, revoke the affected credential through the issuing service and investigate activity before restoring access.
