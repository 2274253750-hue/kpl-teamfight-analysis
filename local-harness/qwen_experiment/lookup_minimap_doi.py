def fetch():
    import requests
    import json
    import os
    path = "qwen_experiment/literature/minimap_paper/openalex_response.json"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    url = "https://api.openalex.org/works/https://doi.org/10.1109/cog67430.2026.11778833"
    try:
        response = requests.get(url, timeout=20)
        with open(path, "w", encoding="utf-8") as f:
            f.write(response.text)
        return url, response.status_code, path
    except Exception as e:
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"url": url, "status": "error", "path": path, "error": str(e)}, f, ensure_ascii=False, indent=2)
        return url, "error", path
