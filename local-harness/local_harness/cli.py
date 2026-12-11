import argparse
import os
import sys
from pathlib import Path

from .config import Settings, read_settings
from .engine import Session, SessionError
from .extensions import Registry, load_plugin, load_skill
from .provider import ModelError, OpenAIProvider


def parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(prog="local-harness", description="本地模型的轻量 agent harness")
    commands = cli.add_subparsers(dest="command", required=True)
    for name, help_text in (("models", "列出模型 ID"), ("chat", "交互式多轮对话"), ("run", "运行一次并输出回答")):
        cmd = commands.add_parser(name, help=help_text, description=help_text)
        cmd.add_argument("--config", type=Path, help="显式加载 TOML 配置")
        cmd.add_argument("--base-url", help="模型服务的 API 根地址，如 http://127.0.0.1:11434/v1")
        if name != "models":
            cmd.add_argument("--model", help="模型 ID，如 gemma3:4b")
            cmd.add_argument("--skill", type=Path, action="append", default=[], help="加载一份 SKILL.md 或其目录，可重复")
            cmd.add_argument("--plugin", type=Path, action="append", default=[], help="加载一个可信的 Python 工具插件，可重复")
            cmd.add_argument("--show-tools", action="store_true", help="在标准错误显示调用的工具名称")
        if name == "run":
            cmd.add_argument("prompt", help="用户输入，传 - 可读取标准输入的全部文本")
    return cli


def make_session(provider: OpenAIProvider, options: Settings, args: argparse.Namespace) -> Session:
    registry = Registry()
    # The same extension may be named by both the config and the CLI.
    if options.max_tool_rounds:
        for plugin in dict.fromkeys(p.resolve() for p in (*options.plugins, *args.plugin)):
            load_plugin(plugin, registry)
    sections = [options.system_prompt]
    for skill in dict.fromkeys(p.resolve() for p in (*options.skills, *args.skill)):
        sections.append(load_skill(skill))
    return Session(
        provider,
        registry,
        system_prompt="\n\n".join(part for part in sections if part.strip()),
        max_tool_rounds=options.max_tool_rounds,
        on_tool_call=show_tool if args.show_tools else None,
    )


def show_tool(name: str) -> None:
    print(f"[tool] {name}", file=sys.stderr, flush=True)


def chat(session: Session, model: str) -> int:
    print(f"模型 {model}    /reset 清空会话    /exit 退出", file=sys.stderr)
    while True:
        try:
            if sys.stdin.isatty():
                print("你> ", end="", file=sys.stderr, flush=True)
            prompt = input()
        except EOFError:
            return 0
        command = prompt.strip()
        if command == "/exit":
            return 0
        if command == "/reset":
            session.reset()
            print("会话已清空。", file=sys.stderr)
        elif command:
            try:
                print(session.ask(prompt), flush=True)
            except (ModelError, SessionError) as exc:
                print(f"本轮失败（{exc}）", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        options = read_settings(args.config)
        key = None
        if options.api_key_env:
            key = os.environ.get(options.api_key_env)
            if not key:
                raise ValueError(f"请先设置环境变量 {options.api_key_env}")
        base_url = args.base_url if args.base_url is not None else options.base_url
        model = getattr(args, "model", None) or options.model
        provider = OpenAIProvider(base_url, model, api_key=key, timeout=options.timeout)
        if args.command == "models" or not model:
            models = provider.list_models()
            if not models:
                raise ValueError("服务未列出模型，请先在模型服务中加载模型，或用 --model 指定已部署模型")
            if args.command == "models":
                for name in models:
                    print(name)
                return 0
            if len(models) != 1:
                raise ValueError("请用 --model 指定其中一个模型 ID\n" + "\n".join(models))
            model = models[0]
            provider = OpenAIProvider(base_url, model, api_key=key, timeout=options.timeout)
        session = make_session(provider, options, args)
        if args.command == "chat":
            return chat(session, model)
        prompt = sys.stdin.read() if args.prompt == "-" else args.prompt
        print(session.ask(prompt))
        return 0
    except (ValueError, OSError, ModelError, SessionError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\n已中断。", file=sys.stderr)
        return 130
