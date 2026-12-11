import os
import json
from pathlib import Path

def one(size, mode, n, config, skills):
    root = Path("qwen_experiment/runs") / config / size / mode / n
    root.mkdir(parents=True, exist_ok=True)
    
    movie_path = root / "movie.mp4"
    analysis_path = root / "analysis.json"
    log_path = root / "log.json"
    
    # Only process if not in the allowed development segments
    if not any(seg in n for seg in ["01", "02", "03", "07", "08", "09"]):
        return
    
    # Skip if movie exists
    if movie_path.exists():
        return
    
    # If analysis exists but no movie, run render
    if analysis_path.exists() and not movie_path.exists():
        try:
            from qwen_experiment.baseline_v1 import run_render
            run_render(size, mode, n, config, skills)
        except Exception as e:
            raise e
        return
    
    # If log exists but no analysis and no movie, preserve failure and original response
    if log_path.exists() and not analysis_path.exists() and not movie_path.exists():
        # Do nothing, just preserve the state
        return
    
    # Otherwise, run draft then render
    try:
        from qwen_experiment.baseline_v1 import run_draft
        run_draft(size, mode, n, config, skills)
    except Exception as e:
        raise e
    
    try:
        from qwen_experiment.baseline_v1 import run_render
        run_render(size, mode, n, config, skills)
    except Exception as e:
        raise e
