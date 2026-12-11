FORMAT = {
    "type": "object",
    "required": ["ratings", "evidence"],
    "properties": {
        "ratings": {
            "type": "array",
            "items": {
                "type": ["number", "null"],
                "enum": [0, 0.5, 1, None]
            }
        },
        "evidence": {
            "type": "array",
            "items": {
                "type": "string"
            }
        }
    },
    "additionalProperties": False
}
