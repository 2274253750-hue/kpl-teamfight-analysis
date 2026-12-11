import json
from pathlib import Path
from local_harness import Registry
from qwen_experiment.png_vision import ask_images

def call(old_log, image, dest):
    old = json.loads(Path(old_log).read_text(encoding='utf-8'))
    r = Registry()
    r.add_tool('see', 'Submit one verified production image', {'type': 'object'}, ask_images)
    return r.invoke('see', dict(model=old['model'], prompt=old['inputs'][0]['prompt'], images=[image], log_path=dest))
