# Adapter directory

Run from the repository root with Python 3.10+ and Node 22+. Set PYTHONPATH to packages/pypi and the repository root. The native examples require their own compilers. These examples run locally. Passing one verifies only the boundary described in its guide.

Run every example with the test command in [Contributing](../CONTRIBUTING.md).

## A. Model instructions

| Guide | Run | Test |
|---|---|---|
| [OpenAI Responses](openai-responses.md) | `python3 adapters/openai-responses/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [OpenAI Chat Completions](openai-chat-completions.md) | `python3 adapters/openai-chat-completions/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [OpenAI Assistants migration](openai-assistants.md) | `python3 adapters/openai-assistants/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Custom GPT instructions](custom-gpt.md) | `python3 adapters/custom-gpt/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [ChatGPT custom instructions](chatgpt-custom-instructions.md) | `python3 adapters/chatgpt-custom-instructions/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Anthropic Messages](anthropic-messages.md) | `python3 adapters/anthropic-messages/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Claude Projects](claude-projects.md) | `python3 adapters/claude-projects/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Claude instructions in CLAUDE.md](claude-md.md) | `python3 adapters/claude-md/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Gemini system instructions](gemini.md) | `python3 adapters/gemini/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Gemini Gems](gems.md) | `python3 adapters/gems/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [xAI Grok](grok.md) | `python3 adapters/grok/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Mistral Chat](mistral.md) | `python3 adapters/mistral/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Meta Llama](llama.md) | `python3 adapters/llama/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Qwen](qwen.md) | `python3 adapters/qwen/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [DeepSeek Chat](deepseek.md) | `python3 adapters/deepseek/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Nous Hermes](hermes.md) | `python3 adapters/hermes/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Other open models](open-models.md) | `python3 adapters/open-models/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Ollama Modelfile](ollama.md) | `python3 adapters/ollama/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [LM Studio](lm-studio.md) | `python3 adapters/lm-studio/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [llama.cpp](llama-cpp.md) | `python3 adapters/llama-cpp/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [vLLM](vllm.md) | `python3 adapters/vllm/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [OpenRouter](openrouter.md) | `python3 adapters/openrouter/example.py` | [Test](../tests/test_surfaces_ab.py) |

## B. Coding tools

| Guide | Run | Test |
|---|---|---|
| [Codex project instructions](codex.md) | `python3 adapters/codex/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Claude Code project instructions](claude-code.md) | `python3 adapters/claude-code/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Claude Code Stop hook](claude-hooks.md) | `python3 adapters/claude-hooks/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Cursor project rule](cursor.md) | `python3 adapters/cursor/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Windsurf workspace rule](windsurf.md) | `python3 adapters/windsurf/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Cline workspace rule](cline.md) | `python3 adapters/cline/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Roo Code workspace rule](roo.md) | `python3 adapters/roo/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Aider conventions](aider.md) | `python3 adapters/aider/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [GitHub Copilot repository instructions](github-copilot.md) | `python3 adapters/github-copilot/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Continue workspace rule](continue.md) | `python3 adapters/continue/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [Zed project instructions](zed.md) | `python3 adapters/zed/example.py` | [Test](../tests/test_surfaces_ab.py) |

## C. Frameworks

| Guide | Run | Test |
|---|---|---|
| [LangChain](langchain.md) | `python3 adapters/langchain/example.py` | [Test](../tests/test_frameworks.py) |
| [LangGraph](langgraph.md) | `python3 adapters/langgraph/example.py` | [Test](../tests/test_frameworks.py) |
| [LlamaIndex](llamaindex.md) | `python3 adapters/llamaindex/example.py` | [Test](../tests/test_frameworks.py) |
| [CrewAI](crewai.md) | `python3 adapters/crewai/example.py` | [Test](../tests/test_frameworks.py) |
| [Microsoft AutoGen AgentChat](autogen.md) | `python3 adapters/autogen/example.py` | [Test](../tests/test_frameworks.py) |
| [Microsoft Semantic Kernel](semantic_kernel.md) | `python3 adapters/semantic_kernel/example.py` | [Test](../tests/test_frameworks.py) |
| [OpenAI Agents SDK](openai_agents.md) | `python3 adapters/openai_agents/example.py` | [Test](../tests/test_frameworks.py) |
| [Vercel AI SDK](vercel-ai-sdk.md) | `node adapters/vercel-ai-sdk/example.mjs` | [Test](../tests/frameworks.test.mjs) |
| [Haystack](haystack.md) | `python3 adapters/haystack/example.py` | [Test](../tests/test_frameworks.py) |
| [DSPy](dspy.md) | `python3 adapters/dspy/example.py` | [Test](../tests/test_frameworks.py) |
| [smolagents](smolagents.md) | `python3 adapters/smolagents/example.py` | [Test](../tests/test_frameworks.py) |

## D. Model Context Protocol

| Guide | Run | Test |
|---|---|---|
| [Model Context Protocol](mcp.md) | `node adapters/mcp/example.mjs` | [Test](../tests/extensions.test.mjs) |

## E. Skills and extensions

| Guide | Run | Test |
|---|---|---|
| [Claude Skill](claude-skills.md) | `python3 adapters/claude-skills/example.py` | [Test](../tests/test_surfaces_ab.py) |
| [OpenAI GPT Actions · legacy integration](openai-gpt-actions.md) | `node adapters/openai-gpt-actions/example.mjs` | [Test](../tests/extensions.test.mjs) |
| [ChatGPT apps and plugins](chatgpt-apps.md) | `node adapters/chatgpt-apps/example.mjs` | [Test](../tests/extensions.test.mjs) |
| [Gemini CLI extensions](gemini-extensions.md) | `node adapters/gemini-extensions/example.mjs` | [Test](../tests/extensions.test.mjs) |
| [Chrome extension](chrome.md) | `node adapters/chrome/example.mjs` | [Test](../tests/extensions.test.mjs) |
| [Firefox extension](firefox.md) | `node adapters/firefox/example.mjs` | [Test](../tests/extensions.test.mjs) |
| [Safari web extension](safari.md) | `node adapters/safari/example.mjs` | [Test](../tests/extensions.test.mjs) |

## F. Gateways

| Guide | Run | Test |
|---|---|---|
| [Node gateway](node-proxy.md) | `node adapters/node-proxy/example.mjs` | [Test](../tests/proxy.test.mjs) |
| [Python gateway](python-proxy.md) | `python3 adapters/python-proxy/example.py` | [Test](../tests/test_proxy.py) |
| [Cloudflare Worker](cloudflare-worker.md) | `node adapters/cloudflare-worker/example.mjs` | [Test](../tests/proxy.test.mjs) |
| [Vercel Edge](vercel-edge.md) | `node adapters/vercel-edge/example.mjs` | [Test](../tests/proxy.test.mjs) |

## G. Products and delivery

| Guide | Run | Test |
|---|---|---|
| [JavaScript for websites and web apps](js-sdk.md) | `node adapters/js-sdk/example.mjs` | [Test](../tests/products.test.mjs) |
| [React report hook](react.md) | `node adapters/react/example.mjs` | [Test](../tests/products.test.mjs) |
| [Swift package for iOS](swift.md) | `sh adapters/swift/run.sh` | [Test](../packages/swift/test.sh) |
| [Kotlin library for Android](kotlin.md) | `sh adapters/kotlin/run.sh` | [Test](../packages/kotlin/test.sh) |
| [Electron desktop apps](electron.md) | `node adapters/electron/example.mjs` | [Test](../tests/products.test.mjs) |
| [Tauri desktop apps](tauri.md) | `node adapters/tauri/example.mjs` | [Test](../tests/products.test.mjs) |
| [Voice agents and call scripts](voice.md) | `node adapters/voice/example.mjs` | [Test](../tests/products.test.mjs) |
| [Slack](slack.md) | `node adapters/slack/example.mjs` | [Test](../tests/products.test.mjs) |
| [Discord](discord.md) | `node adapters/discord/example.mjs` | [Test](../tests/products.test.mjs) |
| [Telegram](telegram.md) | `node adapters/telegram/example.mjs` | [Test](../tests/products.test.mjs) |
| [WhatsApp](whatsapp.md) | `node adapters/whatsapp/example.mjs` | [Test](../tests/products.test.mjs) |
| [SMS text messages](sms.md) | `node adapters/sms/example.mjs` | [Test](../tests/products.test.mjs) |
