import json
from pathlib import Path
from kpl_lab.material import load_case
from kpl_lab.story_prompt import make_prompt
from kpl_lab.production_vision import ask_images
from kpl_lab.media_input import media_inputs

def analyze(n, mode, model, skills, images, log_dir, revision=None):
    c = load_case(n, mode, model)
    prompt = make_prompt(n, mode, model, c, skills, revision)
    combined = media_inputs([c['image']] + images, log_dir)
    response = ask_images(model, prompt, combined, str(log_dir))
    response = json.loads(response)

    # Validate required fields
    if not isinstance(response.get('method'), str):
        raise ValueError("method must be a string")
    if not isinstance(response.get('reason'), str):
        raise ValueError("reason must be a string")
    if not isinstance(response.get('steps'), str):
        raise ValueError("steps must be a string")
    if not isinstance(response.get('caption'), str):
        raise ValueError("caption must be a string")
    stages = response.get('stages', [])
    if not isinstance(stages, list) or len(stages) == 0:
        raise ValueError("stages must be a non-empty list")
    for stage in stages:
        if not isinstance(stage.get('t'), (int, float)):
            raise ValueError("stage.t must be a string")
        if not isinstance(stage.get('note'), str):
            raise ValueError("stage.note must be a string")
        if not isinstance(stage.get('result'), str):
            raise ValueError("stage.result must be a string")

    # Save to analysis.json
    analysis_path = Path(log_dir) / 'analysis.json'
    with analysis_path.open('w', encoding='utf-8') as f:
        json.dump(response, f, ensure_ascii=False, indent=2)

    return response
