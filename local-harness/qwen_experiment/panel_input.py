from qwen_experiment import maybe_crop, compare_panel_png
from local_harness import Registry
from pathlib import Path

def panel_input(image, mode, enabled, directory):
    r = Registry()
    Path(directory).mkdir(parents=True, exist_ok=True)
    crop = maybe_crop.maybe_crop(image, mode, directory, enabled)
    compare_panel_png.register(r)
    return r.invoke('review_canvas', dict(full_frame=image, crop_or_none=crop, dest=str(Path(directory) / 'output.png')))
