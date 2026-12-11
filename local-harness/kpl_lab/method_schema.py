FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "type": "object",
        "required": ["grade", "quote", "reason", "timecode", "alternative"],
        "properties": {
            "grade": {
                "type": "string",
                "enum": ["优选", "合适，但有更优选法", "不适合", "待核"]
            },
            "quote": {
                "type": "string"
            },
            "reason": {
                "type": "string"
            },
            "timecode": {
                "type": "string"
            },
            "alternative": {
                "type": "string"
            }
        },
        "additionalProperties": False
    }
}
