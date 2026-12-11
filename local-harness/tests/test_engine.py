import unittest
from copy import deepcopy

from local_harness.engine import Session, SessionError


def call(call_id, name="echo", arguments='{"text":"hello"}'):
    return {
        "id": call_id, "type": "function",
        "function": {"name": name, "arguments": arguments},
    }


def tool_request(*calls):
    return {
        "role": "assistant", "content": None, "reasoning_content": "tool plan",
        "tool_calls": list(calls),
    }


def reply(text):
    return {"role": "assistant", "content": text}


class ScriptedProvider:
    def __init__(self, *replies):
        self.replies = iter(replies)
        self.requests = []

    def complete(self, messages, tools):
        self.requests.append(deepcopy((messages, tools)))
        item = next(self.replies)
        if isinstance(item, Exception):
            raise item
        return item


class EchoRegistry:
    def __init__(self):
        self.calls = []

    def schemas(self):
        return [{"type": "function", "function": {"name": "echo"}}]

    def invoke(self, name, arguments):
        self.calls.append((name, arguments))
        return arguments["text"]


class SessionTests(unittest.TestCase):
    def test_multiple_calls_preserve_ids_results_and_reasoning(self):
        request = tool_request(call("a"), call("b", arguments='{"text":"two"}'))
        provider = ScriptedProvider(request, reply("finished"), reply("next"), reply("fresh"))
        registry = EchoRegistry()
        events = []
        session = Session(provider, registry, system_prompt="instruction", on_tool_call=events.append)
        self.assertEqual(session.ask("use tools"), "finished")
        first_turn, _ = provider.requests[1]
        self.assertEqual(first_turn[2], request)
        self.assertEqual(first_turn[3:], [
            {"role": "tool", "tool_call_id": "a", "content": "hello"},
            {"role": "tool", "tool_call_id": "b", "content": "two"},
        ])
        self.assertEqual(events, ["echo", "echo"])
        self.assertEqual(session.ask("follow-up"), "next")
        self.assertEqual(provider.requests[2][0][:-1], [*first_turn, reply("finished")])
        session.reset()
        self.assertEqual(session.ask("start over"), "fresh")
        self.assertEqual(provider.requests[3][0], [
            {"role": "system", "content": "instruction"}, {"role": "user", "content": "start over"},
        ])

    def test_bad_arguments_unknown_tool_and_plugin_errors_are_tool_results(self):
        request = tool_request(
            call("a", arguments="{"), call("b", arguments="[]"),
            call("c", name="missing"), call("d", arguments="{}"),
        )
        provider = ScriptedProvider(request, reply("corrected"))
        registry = EchoRegistry()
        events = []
        self.assertEqual(Session(provider, registry, on_tool_call=events.append).ask("p"), "corrected")
        results = provider.requests[-1][0][-4:]
        self.assertEqual([r["tool_call_id"] for r in results], list("abcd"))
        self.assertTrue(all(r["content"].startswith("Tool error:") for r in results))
        self.assertEqual(registry.calls, [("echo", {})])
        self.assertEqual(events, ["echo"])

    def test_round_limit_stops_execution_and_failed_turn_is_not_committed(self):
        provider = ScriptedProvider(
            reply("first answer"), tool_request(call("one")), tool_request(call("two")),
            RuntimeError("model offline"), reply("retry ok"),
        )
        registry = EchoRegistry()
        session = Session(provider, registry, max_tool_rounds=1)
        session.ask("first")
        with self.assertRaisesRegex(SessionError, "round limit"):
            session.ask("discard this")
        with self.assertRaisesRegex(SessionError, "offline"):
            session.ask("failed")
        self.assertEqual(session.ask("retry"), "retry ok")
        self.assertEqual(len(registry.calls), 1)
        self.assertEqual(provider.requests[-1][0], [
            {"role": "user", "content": "first"}, reply("first answer"),
            {"role": "user", "content": "retry"},
        ])

    def test_malformed_batch_is_rejected_before_dispatch(self):
        registry = EchoRegistry()
        provider = ScriptedProvider(tool_request(call("same"), call("same")))
        with self.assertRaisesRegex(SessionError, "distinct"):
            Session(provider, registry).ask("p")
        self.assertFalse(registry.calls)

    def test_disabled_tools(self):
        registry = EchoRegistry()
        provider = ScriptedProvider(tool_request(call("one")))
        with self.assertRaisesRegex(SessionError, "disabled"):
            Session(provider, registry, max_tool_rounds=0).ask("p")
        self.assertFalse(provider.requests[0][1])
        self.assertFalse(registry.calls)
