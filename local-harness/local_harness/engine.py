"""A synchronous, in-memory conversation with an OpenAI-style model provider."""

from __future__ import annotations

import json
from collections.abc import Callable
from copy import deepcopy
from threading import Lock
from typing import Protocol


class ModelProvider(Protocol):
    def complete(self, messages: list[dict], tools: list[dict]) -> dict: ...


class ToolRegistry(Protocol):
    def schemas(self) -> list[dict]: ...

    def invoke(self, name: str, arguments: dict) -> str: ...


class SessionError(RuntimeError):
    """The turn could not finish. Conversation history still ends at the last success."""


def _validate_calls(calls: list) -> None:
    # Validate the entire batch before a plugin can have side effects.
    ids: set[str] = set()
    for call in calls:
        if not isinstance(call, dict) or call.get("type") != "function":
            raise SessionError("Expected a function tool call from the model.")
        call_id = call.get("id")
        if not isinstance(call_id, str) or not call_id.strip() or call_id in ids:
            raise SessionError("Tool calls in the same response need distinct, nonempty IDs.")
        ids.add(call_id)
        function = call.get("function")
        name = function.get("name") if isinstance(function, dict) else None
        if not isinstance(name, str) or not name.strip():
            raise SessionError("The model returned a tool call without a function name.")


class Session:
    """Serialize turns and keep completed conversation history until reset.

    max_tool_rounds counts batches of tool calls per user turn. A value of zero
    disables tools. on_tool_call receives only the tool name, immediately before
    dispatch of an advertised tool with a JSON object as its arguments.
    """

    def __init__(
        self,
        provider: ModelProvider,
        registry: ToolRegistry,
        *,
        system_prompt: str = "",
        max_tool_rounds: int = 6,
        on_tool_call: Callable[[str], None] | None = None,
    ):
        if type(max_tool_rounds) is not int or max_tool_rounds < 0:
            raise SessionError("max_tool_rounds must be a nonnegative integer.")
        self._provider = provider
        self._registry = registry
        self._system_prompt = system_prompt
        self._max_tool_rounds = max_tool_rounds
        self._on_tool_call = on_tool_call
        self._lock = Lock()
        self.reset()

    def reset(self) -> None:
        with self._lock:
            self._history: list[dict] = []
            if self._system_prompt:
                self._history.append({"role": "system", "content": self._system_prompt})

    def ask(self, prompt: str) -> str:
        if not isinstance(prompt, str) or not prompt.strip():
            raise SessionError("Enter a nonempty prompt.")
        with self._lock:
            return self._turn(prompt)

    def _turn(self, prompt: str) -> str:
        messages = deepcopy(self._history)
        messages.append({"role": "user", "content": prompt})
        tools = self._registry.schemas() if self._max_tool_rounds else []
        available = {tool["function"]["name"] for tool in tools}
        for completed_rounds in range(self._max_tool_rounds + 1):
            try:
                reply = self._provider.complete(messages, tools)
            except Exception as exc:
                raise SessionError(str(exc)) from exc
            if not isinstance(reply, dict) or reply.get("role") != "assistant":
                raise SessionError("Expected an assistant message from the model.")
            messages.append(reply)
            calls = reply.get("tool_calls")
            if calls is None or calls == []:
                answer = reply.get("content")
                if not isinstance(answer, str) or not answer.strip():
                    raise SessionError("The model returned an empty final answer.")
                self._history = messages
                return answer
            if not isinstance(calls, list):
                raise SessionError("Expected tool_calls to be an array.")
            if not available:
                raise SessionError("The model requested a tool while tools were disabled.")
            if completed_rounds == self._max_tool_rounds:
                break
            _validate_calls(calls)
            for call in calls:
                result = self._tool_result(call["function"], available)
                messages.append({"role": "tool", "tool_call_id": call["id"], "content": result})
        raise SessionError(f"Reached the tool round limit ({self._max_tool_rounds}).")

    def _tool_result(self, function: dict, available: set[str]) -> str:
        name = function["name"]
        if name not in available:
            return f"Tool error: Unknown tool {name!r}."
        try:
            raw = function.get("arguments")
            arguments = json.loads(raw) if isinstance(raw, str) else None
        except (ValueError, RecursionError):
            arguments = None
        if not isinstance(arguments, dict):
            return "Tool error: arguments must be a JSON object encoded as a string."
        if self._on_tool_call:
            self._on_tool_call(name)
        try:
            result = self._registry.invoke(name, arguments)
        except Exception as exc:
            return f"Tool error: {exc}"
        if not isinstance(result, str):
            return "Tool error: the handler must return text."
        return result
