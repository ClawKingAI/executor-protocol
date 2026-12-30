# Framework checks

A middleware function sits between application code and a model. A callback runs at a particular point in that process. These integrations add the nano rules to the model input. They check visible answer text against the language policy and the four-line format before returning it. The host must still verify the result against actual tool records. A report that passes a language check can contain false claims.

Run the dependency-free checks from the repository root.

```sh
PYTHONPATH=packages/pypi:. python3 -m unittest discover -s tests -p test_frameworks.py -v
node --test tests/frameworks.test.mjs
```

The [Python checks](../tests/test_frameworks.py) and [JavaScript checks](../tests/frameworks.test.mjs) exercise the call contracts with local objects. Every integration also has an offline example in its own folder. The example adds two numbers. It needs no credentials.

## Installed framework checks

The optional tests load the real framework packages with a local stand-in for the model. This separates compatibility with each framework from the behavior of a model service. No hosted model, credentials or provider billing are needed.

| Surface | Package | Runtime check |
|---|---|---|
| [LangChain](langchain.md) | langchain 1.7.1 | Create and invoke a synchronous agent |
| [LangGraph](langgraph.md) | langgraph 1.3.6 | Compile a graph and check its updated message history |
| [LlamaIndex](llamaindex.md) | llama-index-core 0.14.26 | Call a model subclass with native messages |
| [CrewAI](crewai.md) | crewai 1.15.56 | Register, dispatch and remove hooks, including an abort |
| [AutoGen](autogen.md) | autogen-agentchat 0.7.5 | Run an assistant against a local client |
| [Semantic Kernel](semantic_kernel.md) | semantic-kernel 1.48.0 | Run the chat completion base class with a local service |
| [OpenAI Agents](openai_agents.md) | openai-agents 0.30.0 | Run a cloned agent through the SDK runner |
| [Haystack](haystack.md) | haystack-ai 3.6.0 | Call a component with native chat messages |
| [DSPy](dspy.md) | dspy 3.5.1 | Generate a prediction with the library's dummy model |
| [smolagents](smolagents.md) | smolagents 1.26.2 | Exercise the final-answer tool and check console output |
| [Vercel AI SDK](vercel-ai-sdk.md) | ai 7.1.23 | Run ordinary and streamed requests through the wrapped model |

The [Python smoke tests](../tests/frameworks_native.py) support running one adapter at a time in a dedicated environment. The packages do not all accept the same OpenAI client version. In particular, use separate environments for CrewAI and OpenAI Agents. Keep test environments outside the source tree.

With Python 3.12 on macOS or Linux, the following commands create a temporary environment and run only the LangGraph check. Replace the package and test name together to select another framework.

```sh
env_dir=$(mktemp -d)
python3.12 -m venv "$env_dir"
"$env_dir/bin/python" -m pip install langgraph==1.3.6
PYTHONPATH=packages/pypi:. "$env_dir/bin/python" tests/frameworks_native.py Native.test_langgraph
```

Other names are `Native.test_langchain`, `Native.test_llamaindex`, `Native.test_crewai`, `Native.test_autogen`, `Native.test_semantic_kernel`, `Native.test_openai_agents`, `Native.test_haystack`, `Native.test_dspy` and `Native.test_smolagents`. DSPy's dummy model needs NumPy. Semantic Kernel may need an explicit `azure-ai-agents>=1.2.0b3` requirement when a resolver excludes beta dependencies.

The [Vercel smoke test](../tests/frameworks_native.mjs) loads the package from the current directory. Run with Node 22 or newer.

```sh
repo="$PWD"
js_dir=$(mktemp -d)
npm install --prefix "$js_dir" --no-save --ignore-scripts ai@7.1.23 @ai-sdk/provider@4.0.43
(cd "$js_dir" && node --test "$repo/tests/frameworks_native.mjs")
```

The installation commands download packages. The tests exercise local fixtures. Run them without application credentials and keep remote tracing disabled. Repeat against the exact versions in the target application after every upgrade.
