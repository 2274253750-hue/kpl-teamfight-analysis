import os
import json
from pathlib import Path

output_lines = []

# Header row
output_lines.append("relative_path\tid\tfinish_reason\telapsed_seconds\tprompt_tokens\tcompletion_tokens\tmovie_mp4_exists_and_nonempty")

# Iterate over matching files
for run_dir in Path('qwen_experiment/runs').glob('*/*/*/*'):
    log_path = run_dir / 'log.json'
    if not log_path.exists():
        continue
    try:
        with open(log_path, 'r', encoding='utf-8') as f:
            log = json.load(f)
    except json.JSONDecodeError:
        continue

    # Extract required fields
    relative_path = str(run_dir.relative_to(Path('qwen_experiment/runs')))
    id_val = log.get("raw", {}).get("id", "")
    finish_reason = log.get("raw", {}).get("choices", [{}])[0].get("finish_reason", "")
    elapsed_seconds = log.get("inputs", [{}])[0].get("elapsed_seconds", "")
    prompt_tokens = log.get("raw", {}).get("usage", {}).get("prompt_tokens", "")
    completion_tokens = log.get("raw", {}).get("usage", {}).get("completion_tokens", "")
    
    # Check for movie.mp4
    movie_mp4_path = run_dir / 'movie.mp4'
    movie_mp4_exists_and_nonempty = "yes" if movie_mp4_path.exists() and movie_mp4_path.stat().st_size > 0 else "no"
    
    # Assemble line
    output_lines.append(f"{relative_path}\t{id_val}\t{finish_reason}\t{elapsed_seconds}\t{prompt_tokens}\t{completion_tokens}\t{movie_mp4_exists_and_nonempty}")

# Output TSV
print("\n".join(output_lines))
