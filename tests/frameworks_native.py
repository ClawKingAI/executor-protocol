"""Optional SDK tests. No external provider or user credentials are used."""

import asyncio
from contextlib import redirect_stdout
import io
import os
from unittest import TestCase, main
from unittest.mock import patch

from adapters import (autogen, crewai, dspy, haystack, langchain, langgraph,
                      llamaindex, openai_agents, semantic_kernel, smolagents)
from executor_protocol import NANO, filter_output, lint

RAW = "Happy to help! Counted 5."
TASK = "Add 2 and 3"
NOTE = "Show the arithmetic."


class Native(TestCase):
    def assert_prompt(self, prompt):
        self.assertIn(NANO, prompt)
        self.assertIn(NOTE, prompt)

    def assert_filtered(self, output):
        self.assertTrue(lint(RAW))
        self.assertEqual(output, filter_output(RAW))

    def test_langchain(self):
        from langchain.agents import create_agent
        from langchain_core.language_models.fake_chat_models import FakeListChatModel

        seen = []

        class Recorder(FakeListChatModel):
            def _call(self, messages, **kwargs):
                seen.append(messages[0].content)
                return RAW

        agent = create_agent(Recorder(responses=[RAW]), system_prompt=NOTE,
                             middleware=[langchain.middleware()])
        result = agent.invoke({"messages": [{"role": "user", "content": TASK}]})
        self.assert_prompt(seen[0])
        self.assert_filtered(result["messages"][-1].content)

    def test_langgraph(self):
        from langchain_core.language_models.fake_chat_models import FakeListChatModel
        from langgraph.graph import START, END, StateGraph, MessagesState

        seen = []

        class Recorder(FakeListChatModel):
            def _call(self, messages, **kwargs):
                seen.append(messages[0].content)
                return RAW

        build = StateGraph(MessagesState)
        build.add_node("report", langgraph.node(Recorder(responses=[RAW])))
        build.add_edge(START, "report")
        build.add_edge("report", END)
        graph = build.compile()
        result = graph.invoke({"messages": [("system", NOTE), ("user", TASK)]})
        self.assert_prompt(seen[0])
        self.assertEqual(len(result["messages"]), 3)
        self.assert_filtered(result["messages"][-1].content)

    def test_llamaindex(self):
        from llama_index.core.llms import ChatMessage, ChatResponse, MockLLM

        seen = []

        class Recorder(MockLLM):
            def chat(self, messages, **kwargs):
                seen.append(messages[0].content)
                return ChatResponse(message=ChatMessage(role="assistant", content=RAW))

        self.assert_filtered(llamaindex.chat(Recorder(), TASK, NOTE))
        self.assert_prompt(seen[0])

    def test_crewai(self):
        from crewai.hooks import (HookAborted, InterceptionPoint, LLMCallHookContext,
                                  dispatch, unregister_hook)
        from crewai.hooks.llm_hooks import before_llm_call_reducer, after_llm_call_reducer

        pre = InterceptionPoint.PRE_MODEL_CALL
        post = InterceptionPoint.POST_MODEL_CALL
        before, after = crewai.register()
        try:
            ctx = LLMCallHookContext(messages=[{"role": "system", "content": NOTE},
                                               {"role": "user", "content": TASK}], response=RAW)
            dispatch(pre, ctx, reducer=before_llm_call_reducer)
            self.assert_prompt(ctx.messages[0]["content"])
            dispatch(post, ctx, reducer=after_llm_call_reducer)
            self.assert_filtered(ctx.response)
            bad = LLMCallHookContext(messages=[{"role": "system", "content": []}])
            with self.assertRaises(HookAborted):
                dispatch(pre, bad, reducer=before_llm_call_reducer)
        finally:
            unregister_hook(pre, before)
            unregister_hook(post, after)

    def test_autogen(self):
        from autogen_core.models import CreateResult, RequestUsage

        seen = []

        class Client:
            model_info = {"vision": False, "family": "unknown", "function_calling": False,
                          "json_output": False, "structured_output": False}

            async def create(self, messages, **kwargs):
                seen.append(messages[0].content)
                return CreateResult(finish_reason="stop", content=RAW,
                                    usage=RequestUsage(prompt_tokens=0, completion_tokens=0),
                                    cached=False)

        self.assert_filtered(asyncio.run(autogen.run(Client(), TASK, NOTE)))
        self.assert_prompt(seen[0])

    def test_semantic_kernel(self):
        from semantic_kernel.contents import AuthorRole, ChatMessageContent
        from semantic_kernel.connectors.ai import PromptExecutionSettings
        from semantic_kernel.connectors.ai.chat_completion_client_base import ChatCompletionClientBase

        seen = []

        class Service(ChatCompletionClientBase):
            async def _inner_get_chat_message_contents(self, chat_history, settings, **kwargs):
                seen.append(chat_history.messages[0].content)
                return [ChatMessageContent(role=AuthorRole.ASSISTANT, content=RAW)]

            async def _inner_get_streaming_chat_message_contents(self, **kwargs):
                raise AssertionError("Text middleware must use the final response")

        service = Service(ai_model_id="offline")
        result = asyncio.run(semantic_kernel.chat(service, PromptExecutionSettings(), TASK, NOTE))
        self.assert_filtered(result)
        self.assert_prompt(seen[0])

    def test_openai_agents(self):
        from agents import Agent, Model, ModelResponse
        from agents.usage import Usage
        from openai.types.responses import ResponseOutputMessage, ResponseOutputText

        seen = []

        class LocalModel(Model):
            async def get_response(self, system_instructions, *args, **kwargs):
                seen.append(system_instructions)
                part = ResponseOutputText(type="output_text", text=RAW, annotations=[])
                msg = ResponseOutputMessage(id="msg_local", role="assistant", type="message",
                                            status="completed", content=[part])
                return ModelResponse(output=[msg], usage=Usage(), response_id=None)

            def stream_response(self, *args, **kwargs):
                raise AssertionError("Text middleware must use the final response")

        agent = Agent(name="executor", instructions=NOTE, model=LocalModel())
        self.assert_filtered(asyncio.run(openai_agents.run(agent, TASK)))
        self.assert_prompt(seen[0])
        self.assertEqual(agent.instructions, NOTE)

    def test_haystack(self):
        from haystack import component
        from haystack.dataclasses import ChatMessage

        seen = []

        @component
        class Generator:
            @component.output_types(replies=list[ChatMessage])
            def run(self, messages: list[ChatMessage]):
                seen.append(messages[0].text)
                return {"replies": [ChatMessage.from_assistant(text=RAW)]}

        self.assert_filtered(haystack.chat(Generator(), TASK, NOTE))
        self.assert_prompt(seen[0])

    def test_dspy(self):
        import dspy as native
        from dspy.utils import DummyLM

        lm = DummyLM([{"report": RAW}])
        with native.context(lm=lm):
            self.assert_filtered(dspy.predictor(NOTE)(TASK))
        prompt = lm.history[-1]["messages"][0]["content"]
        self.assert_prompt("\n".join(line.strip() for line in prompt.splitlines()))

    def test_smolagents(self):
        from smolagents.models import (ChatMessage, ChatMessageToolCall, ChatMessageToolCallFunction,
                                       MessageRole, Model)

        seen = []

        class LocalModel(Model):
            def generate(self, messages, **kwargs):
                seen.append(messages[0].content[0]["text"])
                fn = ChatMessageToolCallFunction(name="final_answer", arguments={"answer": RAW})
                call = ChatMessageToolCall(function=fn, type="function", id="one")
                return ChatMessage(role=MessageRole.ASSISTANT, tool_calls=[call])

        capture = io.StringIO()
        with redirect_stdout(capture):
            self.assert_filtered(smolagents.run(LocalModel(model_id="offline"), TASK, NOTE))
        self.assertNotIn("Happy to help", capture.getvalue())
        self.assert_prompt(seen[0])


if __name__ == "__main__":
    settings = dict(OPENAI_AGENTS_DISABLE_TRACING="1", HAYSTACK_TELEMETRY_ENABLED="false",
                    OTEL_SDK_DISABLED="true", CREWAI_DISABLE_TELEMETRY="true",
                    HF_HUB_OFFLINE="1", DO_NOT_TRACK="1", LANGSMITH_TRACING="false")
    with patch.dict(os.environ, settings), patch("socket.socket.connect", side_effect=OSError("offline")):
        main(verbosity=2)
