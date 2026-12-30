"""Framework contracts exercised offline without credentials or model calls."""

import asyncio
import dataclasses
import importlib
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, Mock

from adapters import (autogen, crewai, dspy, haystack, langchain, langgraph,
                      llamaindex, openai_agents, semantic_kernel, smolagents)
from adapters.framework_support import checked_text, instructions
from executor_protocol import NANO, filter_output, lint

RAW = "Happy to help! Checked 5 files."
SAFE = "Done: Added 2 and 3\nResult: 2 + 3 = 5\nBlocked: None\nNeeded: None"
TASK = "Count files"
NOTE = "Use the file list."
HERE = Path(__file__).resolve().parents[1]


@dataclasses.dataclass(frozen=True)
class Message:
    content: object
    type: str = "ai"
    metadata: object = None

    def model_copy(self, *, update):
        return dataclasses.replace(self, **update)


@dataclasses.dataclass(frozen=True)
class Request:
    system_message: object

    def override(self, **changes):
        return dataclasses.replace(self, **changes)


@dataclasses.dataclass(frozen=True)
class Response:
    result: list
    structured_response: object = None


class Frameworks(unittest.TestCase):
    def assert_clean(self, actual):
        self.assertTrue(lint(RAW))
        self.assertEqual(actual, filter_output(RAW))
        self.assertFalse(lint(actual))

    def assert_rules(self, text):
        self.assertEqual(text.count(NANO), 1)
        self.assertIn(NOTE, text)

    def test_guards(self):
        self.assert_rules(instructions(instructions(NOTE)))
        self.assertEqual(checked_text(SAFE), SAFE)
        self.assertIn("Blocked: Invalid four-line report", checked_text("Plain answer"))
        self.assert_rules(instructions(NANO + "\n" + NOTE))
        for value in [None, 3, [], "", "  "]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                checked_text(value)
        with self.assertRaises(TypeError):
            instructions(lambda: SAFE)

    def test_langchain_wraps_model_preserving_tools_and_original(self):
        original = Message(RAW, metadata={"tool_calls": [{"name": "ls"}]})
        tool = Message(RAW, "tool")
        request = Request(Message(NOTE, "system", 5))
        handler = Mock(return_value=Response([original, tool]))
        response = langchain.wrap(request, handler, message_type=Message)
        replacement = handler.call_args.args[0].system_message
        self.assert_rules(replacement.content)
        self.assertEqual(replacement.metadata, 5)
        self.assertEqual(request.system_message.content, NOTE)
        self.assert_clean(response.result[0].content)
        self.assertEqual(response.result[0].metadata, original.metadata)
        self.assertIs(response.result[1], tool)
        self.assertEqual(original.content, RAW)

    def test_langchain_absent_system_and_unsupported_output(self):
        handler = Mock(return_value=Response([Message("")]))
        langchain.wrap(Request(None), handler, message_type=Message)
        self.assertEqual(handler.call_args.args[0].system_message.content, NANO)
        for response in [Response([Message(SAFE)], {"text": RAW}), Response([Message([{}])])]:
            with self.subTest(response=response), self.assertRaises(ValueError):
                langchain.wrap(Request(None), lambda req: response, message_type=Message)

    def test_langgraph_returns_only_new_message(self):
        initial = [Message(NOTE, "system"), Message(TASK, "human")]
        model = Mock()
        model.invoke.return_value = Message([{"type": "text", "text": "Happy "},
                                             {"type": "text", "text": "to help! Checked 5 files."}])
        node = langgraph.node(model, message_type=Message)
        out = node({"messages": initial})
        call = model.invoke.call_args.args[0]
        self.assert_rules(call[0].content)
        self.assertEqual(call[1:], initial[1:])
        self.assertEqual(len(out["messages"]), 1)
        self.assert_clean("".join(x["text"] for x in out["messages"][0].content))
        self.assertEqual(initial[0].content, NOTE)
        model.invoke.return_value = Message(SAFE)
        self.assertEqual(node({"messages": initial[1:]})["messages"][0].content, SAFE)
        self.assertEqual(model.invoke.call_args.args[0][0].content, NANO)

    def test_langgraph_stops_on_invalid_state_and_unknown_content(self):
        model = Mock()
        execute = langgraph.node(model, message_type=Message)
        with self.assertRaises(ValueError):
            execute({"messages": []})
        model.invoke.assert_not_called()
        state = {"messages": [Message(TASK, "human")]}
        for invalid in [Message(TASK, "human"), Message(None), Message([{"type": "text"}])]:
            model.invoke.return_value = invalid
            with self.assertRaises(ValueError):
                execute(state)
        valid = Message([{"type": "text", "text": SAFE}])
        model.invoke.return_value = valid
        self.assertIs(execute(state)["messages"][0], valid)

    def test_llamaindex_chat_message(self):
        model = Mock()
        model.chat.return_value.message.content = RAW
        self.assert_clean(llamaindex.chat(model, TASK, NOTE, message_type=SimpleNamespace))
        system, user = model.chat.call_args.args[0]
        self.assertEqual((system.role, user.role, user.content), ("system", "user", TASK))
        self.assert_rules(system.content)

    def test_crewai_hooks_preserve_list_identity_and_avoid_duplicates(self):
        initial = [{"role": "system", "content": NOTE}, {"role": "user", "content": TASK}]
        context = SimpleNamespace(messages=initial, response=RAW)
        crewai.before(context)
        crewai.before(context)
        self.assertIs(context.messages, initial)
        self.assertEqual(initial[-1]["content"], TASK)
        system = [m["content"] for m in initial if m["role"] == "system"]
        self.assert_rules("\n".join(system))
        self.assert_clean(crewai.after(context))
        context.response = None
        self.assertIsNone(crewai.after(context))
        only_user = SimpleNamespace(messages=[{"role": "user", "content": TASK}])
        crewai.before(only_user)
        self.assertEqual(only_user.messages[0], {"role": "system", "content": NANO})

    def test_autogen_requires_an_answer_from_the_agent(self):
        agent = Mock()
        agent.run = AsyncMock(return_value=SimpleNamespace(
            messages=[SimpleNamespace(source="executor", content=RAW)]))
        factory = Mock(return_value=agent)
        result = asyncio.run(autogen.run("client", TASK, NOTE, agent_type=factory))
        self.assert_rules(factory.call_args.kwargs["system_message"])
        self.assertEqual(factory.call_args.kwargs["model_client"], "client")
        agent.run.assert_awaited_once_with(task=TASK)
        self.assert_clean(result)
        for messages in [[], [SimpleNamespace(source="user", content=TASK)]]:
            agent.run.return_value = SimpleNamespace(messages=messages)
            with self.assertRaises(ValueError):
                asyncio.run(autogen.run("client", TASK, agent_type=factory))

    def test_semantic_kernel_uses_settings_and_history(self):
        service = Mock()
        service.get_chat_message_content = AsyncMock(return_value=Message(RAW))
        history = Mock()
        self.assert_clean(asyncio.run(semantic_kernel.chat(
            service, "settings", TASK, NOTE, history_type=lambda: history)))
        self.assert_rules(history.add_system_message.call_args.args[0])
        history.add_user_message.assert_called_once_with(TASK)
        service.get_chat_message_content.assert_awaited_once_with(
            chat_history=history, settings="settings")
        service.get_chat_message_content.return_value = None
        with self.assertRaises(ValueError):
            asyncio.run(semantic_kernel.chat(service, "s", TASK, history_type=lambda: history))

    def test_openai_agents_runner_returns_only_final_text(self):
        runner = Mock()
        runner.run = AsyncMock(return_value=SimpleNamespace(final_output=RAW))
        agent = Mock(instructions=NOTE)
        self.assert_clean(asyncio.run(openai_agents.run(agent, TASK, runner=runner)))
        self.assert_rules(agent.clone.call_args.kwargs["instructions"])
        runner.run.assert_awaited_once_with(agent.clone.return_value, TASK)
        self.assertEqual(agent.instructions, NOTE)
        agent.instructions = lambda *_: NOTE
        with self.assertRaises(TypeError):
            asyncio.run(openai_agents.run(agent, TASK, runner=runner))
        self.assertEqual(runner.run.await_count, 1)

    def test_haystack_chat_generator(self):
        types = Mock(from_system=lambda text: ("system", text), from_user=lambda text: ("user", text))
        generator = Mock()
        generator.run.return_value = {"replies": [SimpleNamespace(texts=[RAW], tool_calls=[])]}
        self.assert_clean(haystack.chat(generator, TASK, NOTE, message_type=types))
        (role, system), user = generator.run.call_args.kwargs["messages"]
        self.assertEqual((role, user), ("system", ("user", TASK)))
        self.assert_rules(system)
        for replies in [[], [SimpleNamespace(texts=[], tool_calls=[1])], [1, 2]]:
            generator.run.return_value = {"replies": replies}
            with self.assertRaises(ValueError):
                haystack.chat(generator, TASK, message_type=types)

    def test_dspy_signature_and_prediction(self):
        api = Mock()
        api.Predict.return_value.return_value.report = RAW
        predict = dspy.predictor(NOTE, api=api)
        self.assert_clean(predict(TASK))
        api.Signature.assert_called_once_with("task -> report")
        signature = api.Signature.return_value
        self.assert_rules(signature.with_instructions.call_args.args[0])
        api.Predict.assert_called_once_with(signature.with_instructions.return_value)
        api.Predict.return_value.assert_called_once_with(task=TASK)

    def test_smolagents_no_tools_by_default(self):
        factory = Mock()
        factory.return_value.run.return_value = RAW
        self.assert_clean(smolagents.run("model", TASK, NOTE, agent_type=factory))
        self.assert_rules(factory.call_args.kwargs["instructions"])
        self.assertEqual(factory.call_args.kwargs["tools"], [])
        self.assertEqual(factory.call_args.kwargs["model"], "model")
        self.assertEqual(factory.call_args.kwargs["verbosity_level"], -1)
        factory.return_value.run.assert_called_once_with(TASK, stream=False, return_full_result=False)

    def test_python_examples(self):
        env = dict(os.environ, PYTHONPATH=f"packages/pypi{os.pathsep}.")
        for adapter in (langchain, langgraph, llamaindex, crewai, autogen, semantic_kernel,
                        openai_agents, haystack, dspy, smolagents):
            with self.subTest(adapter=adapter.__name__):
                example = importlib.import_module(adapter.__name__ + ".example")
                run = subprocess.run([sys.executable, example.__file__], check=True,
                                     cwd=HERE, env=env, text=True, capture_output=True, timeout=10)
                self.assertEqual(run.stdout.strip(), SAFE)


if __name__ == "__main__":
    unittest.main()
