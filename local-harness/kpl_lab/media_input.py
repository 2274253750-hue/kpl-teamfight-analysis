from pathlib import Path
from local_harness import Registry, load_plugin

def media_inputs(paths, log_dir):
    if len(paths) == 1:
        return paths
    r = Registry()
    load_plugin(Path(__file__).with_name('sheet.py'), r)
    return [r.invoke('sheet', dict(paths=paths, out_path=str(Path(log_dir) / 'input_sheet'), width=544))]
