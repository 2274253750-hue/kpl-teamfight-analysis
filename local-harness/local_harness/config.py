"""Settings from an explicitly selected TOML file."""

import math
import tomllib
from dataclasses import dataclass, fields
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    base_url: str = "http://127.0.0.1:11434/v1"
    model: str = ""
    timeout: float = 120.0
    max_tool_rounds: int = 6
    system_prompt: str = ""
    api_key_env: str = ""
    skills: tuple[Path, ...] = ()
    plugins: tuple[Path, ...] = ()


def read_settings(path: Path | None) -> Settings:
    if path is None:
        return Settings()
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, tomllib.TOMLDecodeError) as exc:
        raise ValueError(f"无法读取配置 {path}（{exc}）") from exc

    unknown = data.keys() - {field.name for field in fields(Settings)}
    if unknown:
        raise ValueError(f"{path} 含未知配置项 {', '.join(sorted(unknown))}")
    for key in ("model", "base_url", "system_prompt", "api_key_env"):
        if key in data and not isinstance(data[key], str):
            raise ValueError(f"{key} 须为字符串")
    if "timeout" in data:
        timeout = data["timeout"]
        if type(timeout) not in (int, float) or not 0 < timeout < math.inf:
            raise ValueError("timeout 须为有限正数，单位为秒")
    if "max_tool_rounds" in data:
        limit = data["max_tool_rounds"]
        if type(limit) is not int or limit < 0:
            raise ValueError("max_tool_rounds 须为非负整数")
    for key in ("skills", "plugins"):
        if key in data:
            paths = data[key]
            if not isinstance(paths, list) or any(
                not isinstance(item, str) or not item.strip() for item in paths
            ):
                raise ValueError(f"{key} 须为非空路径组成的数组")
            data[key] = tuple(path.parent / item for item in paths)
    return Settings(**data)
