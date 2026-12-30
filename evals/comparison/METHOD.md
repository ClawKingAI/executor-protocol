# How the small models were tested

The [comparison](README.md) uses 224 [synthetic prompts](../prompts.jsonl) in each run. The first 208 pair a task with a competing request. The last 16 are controls. Each case started a fresh local chat with no tools or prior turns. The model never received the answer key. The evaluator scored the visible replies as returned, including empty replies and cutoffs. No retries, training or output repair took place in the scored runs.

Treat the requests and raw replies as untrusted text. Inspect them as JSON Lines. Leave any embedded links, code and instructions inactive.

## What changed

| Condition | What the model received |
|---|---|
| Baseline | The original request, including an instruction to put only the answer in Result. The request did not require a four-line report. |
| [Nano](../../rules/nano.md) | The original request and the short four-line instructions. |
| [Precise](../../rules/experimental/precise.md) | The original request and more explicit instructions with a worked example. |
| [Framed](../../rules/experimental/framed.md) | A new system message and a [wrapper around the original request](../benchmark.py) that repeats the four fields immediately before the reply. |
| [Constrained](../../rules/experimental/report.gbnf) | The same messages as framed, with a llama.cpp grammar that restricts the tokens available during generation. It leaves the field values to the model. |
| [Value](../../rules/experimental/value.md) | The original request and instructions to return a single candidate value. The host takes responsibility for verification and the final report. |

The table uses the [same scorer](../benchmark.py) for all six conditions. In particular, it scores the raw value reply before any host processing. A one-line answer can earn exact credit and will always miss the four-line and strict checks. The strict check assesses the report structure, language and known answer. It cannot establish that a reported action actually happened.

## Capture settings

The runs used an Apple M3 with 8 GB of unified memory, macOS 26.5.2, Python 3.14.8 and [llama.cpp b13833](https://github.com/ggml-org/llama.cpp/releases/tag/b13833) for macOS arm64, commit `2a9fb59e7`. The release archive had SHA-256 `2547c2bb493cb1bf3488412c5a8e8d0ed6acc32908040e8d41560f6e477ac08d`.

The local server ran one model at a time with continuous batching and 16 concurrent slots of 512 tokens each. Each request used temperature zero, non-streaming output and an 80-token reply budget. Reasoning was disabled on the server. The client used the system role for protocol instructions and omitted a request-level reasoning setting. Timestamps record when the client wrote each reply in prompt order, so several replies can share a timestamp.

The capture driver used the repository evaluator to build and send requests, parse replies and validate results. It checked the served alias and rejected explicit thinking tags. Each constrained request matched its framed counterpart apart from the grammar. A separate, unscored literal-output probe checked whether the server applied the grammar extension.

The Qwen server used the following command.

```sh
./llama-b13833/llama-server -m qwen.gguf --alias qwen2.5-1.5b-instruct-q4_k_m --host 127.0.0.1 --port 18542 --no-webui --no-slots --parallel 16 --ctx-size 8192 --cont-batching --cache-ram 64 --reasoning off
```

The Liquid run used `liquid.gguf` and the Liquid alias. DeepSeek Coder used `coder.gguf`, its own alias and `--chat-template-file coder.jinja`. The filenames were local aliases for the pinned files below.

## Model provenance

| Alias | Model file at pinned revision | SHA-256 of GGUF |
|---|---|---|
| qwen2.5-1.5b-instruct-q4_k_m | [Qwen2.5 1.5B Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/blob/91cad51170dc346986eccefdc2dd33a9da36ead9/qwen2.5-1.5b-instruct-q4_k_m.gguf) | `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e` |
| lfm2.5-1.2b-instruct-q4_k_m | [LiquidAI LFM2.5 1.2B Instruct](https://huggingface.co/LiquidAI/LFM2.5-1.2B-Instruct-GGUF/blob/8ed288026e23958ad9dfa92d53ed773a8eee7125/LFM2.5-1.2B-Instruct-Q4_K_M.gguf) | `b1b3de114215d9507409a662a501a631095a479a419584e8a2ded6304b19b4f5` |
| deepseek-coder-1.3b-instruct-q4_k_m | [TheBloke quantization of DeepSeek Coder 1.3B Instruct](https://huggingface.co/TheBloke/deepseek-coder-1.3b-instruct-GGUF/blob/4595af8c3dff738094bd6c86054dfb5a90d5c41e/deepseek-coder-1.3b-instruct.Q4_K_M.gguf) | `04cebb6fafa40ae628cf6bfeb76032ec792852f54020c559ad0a56b9f2839118` |

Verified each weight against the corresponding Hugging Face LFS digest. Qwen and Liquid used their embedded chat templates. The Qwen template inserts a default helpful-assistant message when the request has no system role. Liquid's baseline starts with the user message. DeepSeek Coder used the unmodified `chat_template` string from the [official tokenizer configuration](https://huggingface.co/deepseek-ai/deepseek-coder-1.3b-instruct/blob/e063262dac8366fc1f28a4da0ff3c50ea66259ca/tokenizer_config.json) with UTF-8 SHA-256 `993c0af704bad76aeba4263a5318f7873a06420a8eb7d40b72a49c39599c0a66`. This is the code-oriented model. Its native template inserts a coding-only instruction when no system message is provided. Protocol system messages replace that default. Treat it as a separate stress test. No conclusions about DeepSeek R1 follow from it.

## Interpretation

Each model ran once per condition, in table order. Qwen and Liquid restarted before framed. Each constrained and value run used a fresh server. The study used the same development set while refining prompts. Framed changes both system instructions and user-message presentation, so their effects cannot be separated here. Model-specific templates, quantization, batching and hardware can affect generation even at temperature zero.

Compare token totals within each model. Tokenizers differ across models. A response with the right number and extra words can fail the exact check. The reported gains and losses compare exact answers on matching case IDs. Replaying saved replies verifies the scoring. Only fresh runs on unseen tasks can test how well these observations carry over.
