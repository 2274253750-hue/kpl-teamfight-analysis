import urllib.request
import json

def experiment_model_versions():
    url = "http://127.0.0.1:11434/api/tags"
    with urllib.request.urlopen(url) as response:
        data = json.loads(response.read().decode())
        result = {}
        for model in data.get("models", []):
            if model.get("name") == "qwen3-vl:4b-instruct-q4_K_M":
                result["qwen3-vl:4b-instruct-q4_K_M"] = {
                    "digest": model.get("digest"),
                    "size": model.get("size"),
                    "quantization_level": model.get("details", {}).get("quantization_level")
                }
            elif model.get("name") == "qwen3-vl:8b-instruct-q4_K_M":
                result["qwen3-vl:8b-instruct-q4_K_M"] = {
                    "digest": model.get("digest"),
                    "size": model.get("size"),
                    "quantization_level": model.get("details", {}).get("quantization_level")
                }
        return result

def register(registry):
    registry.add_tool("experiment_model_versions", "返回本地部署模型的精确版本信息", {
        "type": "object",
        "properties": {}
    }, experiment_model_versions)
