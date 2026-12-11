"""Opt-in, single-file Python tools and Markdown skills."""

from __future__ import annotations

import json
import re
import runpy
from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class _Tool:
    description: str
    parameters: dict
    handler: Callable


class Registry:
    """Tools exposed to the model. Handlers receive keyword arguments."""

    def __init__(self) -> None:
        self._tools: dict[str, _Tool] = {}

    def add_tool(
        self, name: str, description: str, parameters: dict, handler: Callable
    ) -> None:
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", name):
            raise ValueError("Tool name must contain 1–64 ASCII letters, digits, '_' or '-'")
        if name in self._tools:
            raise ValueError(f"Tool already registered: {name}")
        if not isinstance(description, str) or not description.strip():
            raise ValueError(f"Tool '{name}' needs a description")
        if not isinstance(parameters, dict) or parameters.get("type") != "object":
            raise ValueError(f"Tool '{name}' needs an object parameter schema")
        try:
            json.dumps(parameters, allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Invalid JSON in parameter schema for '{name}': {exc}") from exc
        if not callable(handler):
            raise ValueError(f"Tool '{name}' needs a callable handler")
        self._tools[name] = _Tool(description, deepcopy(parameters), handler)

    def schemas(self) -> list[dict]:
        return [
            {
                "type": "function",
                "function": {
                    "name": name,
                    "description": tool.description,
                    "parameters": deepcopy(tool.parameters),
                },
            }
            for name, tool in self._tools.items()
        ]

    def invoke(self, name: str, arguments: dict) -> str:
        tool = self._tools.get(name)
        if tool is None:
            raise ValueError(f"Unknown tool: {name}")
        if not isinstance(arguments, dict):
            raise ValueError(f"Arguments for '{name}' must be a JSON object")
        try:
            result = tool.handler(**arguments)
            if isinstance(result, str):
                return result
            return json.dumps(result, ensure_ascii=False, allow_nan=False)
        except Exception as exc:
            raise ValueError(f"Tool '{name}' failed: {exc}") from exc


def load_plugin(path: Path, registry: Registry) -> None:
    """Execute an explicitly selected local plugin and collect its tools."""
    path = Path(path).resolve()
    if path.suffix.lower() != ".py" or not path.is_file():
        raise ValueError(f"Expected a Python plugin file: {path}")
    previous = registry._tools.copy()
    try:
        namespace = runpy.run_path(str(path), run_name=f"local_plugin_{path.stem}")
        register = namespace.get("register")
        if not callable(register):
            raise ValueError("Plugin must define register(registry)")
        register(registry)
    except Exception as exc:
        registry._tools = previous
        raise ValueError(f"Could not load plugin '{path}': {exc}") from exc


def load_skill(path: Path) -> str:
    """Read skill instructions, stripping an optional YAML front matter block."""
    path = Path(path)
    if path.is_dir():
        path = path / "SKILL.md"
    if path.suffix.lower() != ".md":
        raise ValueError(f"Expected a Markdown skill file: {path}")
    try:
        body = path.read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeError) as exc:
        raise ValueError(f"Could not read skill '{path}': {exc}") from exc
    lines = body.splitlines()
    if lines and lines[0].rstrip() == "---":
        for index, line in enumerate(lines[1:], start=1):
            if line.rstrip() in {"---", "..."}:
                body = "\n".join(lines[index + 1:]).strip()
                break
        else:
            raise ValueError(f"Unclosed front matter in skill '{path}'")
    if not body:
        raise ValueError(f"Skill '{path}' has no instructions")
    return body
