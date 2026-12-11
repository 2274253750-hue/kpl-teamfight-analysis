from kpl_lab.rating_schema import FORMAT
import base64
import hashlib
import os
import time
from pathlib import Path
from typing import List

from kpl_lab.serial_provider import OpenAIProvider

def ask_images(model: str, prompt: str, images: List[str], log_path: str) -> str:
    if model not in {"qwen3-vl:4b-instruct-q4_K_M", "qwen3-vl:8b-instruct-q4_K_M"}:
        raise ValueError("Model must be one of: qwen3-vl:4b-instruct-q4_K_M, qwen3-vl:8b-instruct-q4_K_M")
    
    prov = OpenAIProvider("http://127.0.0.1:11434/v1", model, timeout=600)
    parts = [{"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(Path(p).read_bytes()).decode("ascii")}} for p in images]
    parts.append({"type": "text", "text": prompt})
    payload = {"model": model, "messages": [{"role": "user", "content": parts}], "temperature": 0, "max_tokens": 2400, "response_format": FORMAT}
    os.makedirs(log_path, exist_ok=True)
    log_file = Path(log_path) / "log.json"
    log_data = []
    start = time.time()
    try:
        raw = prov._request("chat/completions", payload)
    except Exception as e:
        raise e
    end = time.time()
    for p in images:
        sha256 = hashlib.sha256(Path(p).read_bytes()).hexdigest()
        log_data.append({
            "prompt": prompt,
            "image_sha256": sha256,
            "image_path": p,
            "elapsed_seconds": end - start
        })
    with open(log_file, "w", encoding="utf-8") as f:
        import json
        json.dump({'inputs': log_data, 'model': model, 'raw': raw}, f, ensure_ascii=False, indent=2)
    return raw["choices"][0]["message"]["content"]
