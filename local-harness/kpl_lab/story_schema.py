FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "storyboard",
        "strict": True,
        "schema": {
            "type": "object",
            "required": ["method", "reason", "steps", "caption", "stages"],
            "additionalProperties": False,
            "properties": {
                "method": {"type": "string"},
                "reason": {"type": "string"},
                "steps": {"type": "string"},
                "caption": {"type": "string"},
                "stages": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "required": ["t", "note", "result"],
                        "additionalProperties": False,
                        "properties": {
                            "t": {"type": "number"},
                            "note": {"type": "string"},
                            "result": {"type": "string"}
                        }
                    }
                }
            }
        }
    }
}
