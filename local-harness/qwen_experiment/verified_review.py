import json
import sys
from pathlib import Path
import hashlib

from kpl_lab.list_pairs import list_pairs

def sha256_file(path: Path) -> str:
    hash_sha256 = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_sha256.update(chunk)
    return hash_sha256.hexdigest()

def raw_review(logpath):
    with open(logpath, 'r', encoding='utf-8') as f:
        log = json.load(f)
    model = log['model']
    image_sha256 = log['inputs'][0]['image_sha256']
    prompt = log['inputs'][0]['prompt']
    raw_id = log['raw']['id']
    first_choice = log['raw']['choices'][0]
    finish_reason = first_choice['finish_reason']
    message_content = first_choice['message']['content']
    response_dict = json.loads(message_content)
    return (model, image_sha256, prompt, raw_id, finish_reason, response_dict)

def verified_review(case_dir, judge):
    case_dir = Path(case_dir)
    judge_dir = case_dir / f"review/{judge}"
    
    # Verify directory exists
    if not judge_dir.exists():
        raise FileNotFoundError(f"Review directory not found: {judge_dir}")

    # Read actual sheet and prompt
    actual_sheet_path = case_dir / "image.txt"
    if not actual_sheet_path.exists():
        raise FileNotFoundError(f"Image file not found: {actual_sheet_path}")
    actual_prompt_path = case_dir / "prompt.txt"
    if not actual_prompt_path.exists():
        raise FileNotFoundError(f"Prompt file not found: {actual_prompt_path}")
    
    actual_sheet_sha256 = sha256_file(actual_sheet_path.read_text(encoding='utf-8-sig').strip())
    actual_prompt_text = actual_prompt_path.read_text(encoding='utf-8-sig')

    # Read log
    log_path = judge_dir / "log.json"
    if not log_path.exists():
        raise FileNotFoundError(f"Log file not found: {log_path}")
    
    try:
        model, image_sha256, prompt, raw_id, finish_reason, response_dict = raw_review(log_path)
    except Exception as e:
        raise RuntimeError(f"Failed to parse raw review log: {e}")

    # Verify model matches expected
    expected_model = f"qwen3-vl:{judge}b-instruct-q4_K_M"
    if model != expected_model:
        raise ValueError(f"Model mismatch: expected {expected_model}, got {model}")

    # Verify image hash
    if image_sha256 != actual_sheet_sha256:
        raise ValueError(f"Image SHA256 mismatch: expected {actual_sheet_sha256}, got {image_sha256}")

    # Verify prompt
    if prompt != actual_prompt_text:
        raise ValueError(f"Prompt mismatch: expected {actual_prompt_text!r}, got {prompt!r}")

    # Verify finish reason
    if finish_reason != "stop":
        raise ValueError(f"Finish reason mismatch: expected 'stop', got {finish_reason}")

    # Verify parsed response
    response_txt_path = judge_dir / "response.txt"
    if not response_txt_path.exists():
        raise FileNotFoundError(f"Response file not found: {response_txt_path}")
    
    parsed_response = response_dict
    with open(response_txt_path, 'r', encoding='utf-8') as f:
        saved_response = json.load(f)
    
    if parsed_response != saved_response:
        raise ValueError(f"Response content mismatch between parsed and saved: {parsed_response} vs {saved_response}")

    return {
        "request_id": raw_id,
        "original_response": response_dict,
        "verified_hashes": {
            "image_sha256": actual_sheet_sha256,
            "prompt_sha256": hashlib.sha256(actual_prompt_text.encode('utf-8')).hexdigest(),
            "model": expected_model
        }
    }
