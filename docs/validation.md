# What was checked

A local check covers the inputs and outputs named below. Reproduce the portable and native suites with [the test instructions](../CONTRIBUTING.md). The [directory](adapters.md) maps each adapter to an executable example, its guide and its tests. The counts refer to this release.

| Boundary | Observed | Outside this check |
|---|---|---|
| Operator output | [Command tests](../tests/test_enforce.py) verified that rejected text, malformed bytes and disagreements with the host release zero output bytes. A matching readback passed. | Authentication of the operator and origin of a host record |
| Human authority | A temporary database retained stops and one-use decisions across reopen. [Fault tests](../tests/test_domains.py) exercise five domains. | Certification, control of live equipment, revocation at an external service |
| Model and editor instructions | Request construction, file placement, template handling and error paths run locally. See the [adapter tests](../tests/test_surfaces_ab.py). | Third-party accounts, each editor loading the files, discontinued APIs |
| Frameworks | [Eleven installed libraries](framework-checks.md) used local model doubles. A double supplies a known answer to isolate the integration. | A paid or hosted provider call through each library |
| MCP | A separate local client negotiated versions 2025-11-25 and 2026-07-28 over standard input and output and over HTTP. The tool returned one and zero findings for the two inputs. Resource and prompt content matched. Both npm archives were installed together for the executable test. | A public registry listing or live ChatGPT connector |
| Browser | Headless Chrome loaded the extension, selected text and detected a changed response. Pause and resume were exercised. Firefox accepted and removed the temporary extension. A separate Firefox page test exercised the reader. All three packages built. | Firefox popup interaction, Safari conversion and signing, protected pages and every possible site layout |
| Gateways | Both local listeners streamed a real qwen3.5:9b answer to 3 + 4. Each returned HTTP 200, 30 data events, the value 7, a normal stop and an end marker. Controlled streams tested split phrases, malformed events and client cancellation. Both listeners in enforcement mode withheld the shared invalid response set and synthetic credential echoes. Four local Chat Completions and Responses checks against the same model returned 457 for 181 + 276 under that mode. The prompt omitted the expected sum. See [parser timing](../proxy/README.md). | Edge deployment, total latency under production load, provider-wide compatibility |
| Product adapters | The web library and React were exercised with local page content at desktop and phone widths. Swift and Kotlin ran 139 shared cases with host compilers. Desktop and messaging examples check the output sent to a delivery boundary. | Installed phone or desktop apps, app review, actual calls or message delivery |
| Evaluation | [Six recorded runs](../evals/leaderboard.md) cover two local models and three instruction conditions. The offline replay rechecks every answer. | Other models, repeatability, factual truth of free-form reports and real tool safety |

## Deployment acceptance

1. Name the authorized operator and test a rejected action with no side effect.
2. Run the actual host against one known clean and one prohibited report. Inspect the downstream destination for leakage. Try a correct-looking report with a false receipt. Verify that independent evidence is required.
3. Stop during a pending action, restart the host and reconcile the original action before retrying. Inspect the destination for duplicates.
4. Disconnect the service that supplies evidence. Check that the report states what remains unknown and that further unsafe actions stop.
5. Exercise the actual user delivery path and record the release version, test conditions, return codes, observed result and limits. Keep private payloads and credentials out of public logs.

The [security guide](../SECURITY.md) describes the trust boundary. A successful build alone cannot verify any deployed service.
