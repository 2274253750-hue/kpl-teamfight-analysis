import json
from pathlib import Path

def read_arm(arm, size, mode, clip):
    root = Path('qwen_experiment/runs') / arm / size / mode / clip
    movie_path = root / 'movie.mp4'
    log_path = root / 'log.json'
    
    if not log_path.exists():
        return False, 'pending', ''
    
    with log_path.open('r', encoding='utf-8') as f:
        data = json.load(f)
    
    finish_reason = data.get('raw', {}).get('choices', [{}])[0].get('finish_reason', 'pending')
    request_id = data.get('raw', {}).get('id', '')
    
    movie_nonempty = movie_path.exists() and movie_path.stat().st_size > 0
    
    return movie_nonempty, finish_reason, request_id
