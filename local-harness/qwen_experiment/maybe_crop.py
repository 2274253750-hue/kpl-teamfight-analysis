import json
from kpl_lab.panels import register
from local_harness import Registry

def maybe_crop(image, mode, log_dir, enabled):
    if not enabled:
        return None
    registry = Registry()
    register(registry)
    result = registry.invoke('inspect_panel', {'image': image, 'mode': mode, 'log_dir': log_dir})
    return json.loads(result)[0]
