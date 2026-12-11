import json
import pathlib

def finish(dest):
    log_path = pathlib.Path(dest) / "log.json"
    analysis_path = pathlib.Path(dest) / "analysis.json"
    
    if not log_path.exists():
        raise FileNotFoundError(f"Log file not found: {log_path}")
    
    with log_path.open('r', encoding='utf-8') as f:
        data = json.load(f)
    
    if not isinstance(data, dict) or "raw" not in data:
        raise ValueError("Invalid log file structure")
    
    raw_data = data["raw"]
    if not isinstance(raw_data, dict) or "choices" not in raw_data:
        raise ValueError("Invalid raw structure")
    
    choices = raw_data["choices"]
    if not isinstance(choices, list) or len(choices) == 0:
        raise ValueError("No choices found in raw data")
    
    choice = choices[0]
    if not isinstance(choice, dict) or "finish_reason" not in choice or "message" not in choice:
        raise ValueError("Missing finish_reason or message in choice")
    
    finish_reason = choice["finish_reason"]
    if finish_reason != "stop":
        raise ValueError(f"Finish reason must be 'stop', got '{finish_reason}'")
    
    message = choice["message"]
    if not isinstance(message, dict) or "content" not in message:
        raise ValueError("Missing message content")
    
    content = message["content"]
    try:
        json.loads(content)  # Validate that content is a valid JSON object
    except json.JSONDecodeError:
        raise ValueError("Content is not a valid JSON object")
    
    # Save original message content verbatim UTF-8 in analysis.json
    with analysis_path.open('xb') as f:
        f.write(content.encode('utf-8'))
