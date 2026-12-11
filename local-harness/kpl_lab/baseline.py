import sys
from pathlib import Path
from kpl_lab.material import load_case
from kpl_lab.vision import ask_images
from local_harness import Registry

size, mode, n = sys.argv[1:4]
model = f'qwen3-vl:{size}b-instruct-q4_K_M'
c = load_case(n, mode, model)
r = Registry()
r.add_tool('ask_images', 'Submit local vision request', {'type': 'object'}, ask_images)
log_dir = Path(__file__).parent / 'runs' / 'initial' / size / mode / n
log_dir.mkdir(parents=True, exist_ok=True)
result = r.invoke('ask_images', dict(model=model, prompt=c['input_text'], images=[c['image']], log_path=str(log_dir)))
with open(log_dir / 'raw.txt', 'w', encoding='utf-8') as f:
    f.write(result)
