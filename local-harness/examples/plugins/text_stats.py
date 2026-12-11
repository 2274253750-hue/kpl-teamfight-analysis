"""An example local tool that counts the text supplied by the model."""


def text_stats(text: str) -> dict:
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    return {"characters": len(text), "lines": len(text.splitlines())}


def register(registry):
    registry.add_tool(
        name="text_stats",
        description="统计给定文本的 Unicode 字符数和行数。字符数包含换行符。",
        parameters={
            "type": "object",
            "properties": {"text": {"type": "string", "description": "待统计的完整文本"}},
            "required": ["text"],
            "additionalProperties": False,
        },
        handler=text_stats,
    )
