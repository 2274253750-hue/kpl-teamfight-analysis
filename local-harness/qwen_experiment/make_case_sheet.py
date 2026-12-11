import local_harness
from qwen_experiment.review_paths import review_paths
from local_harness import Registry

def make_case_sheet(bundle, item_image, dest, width=384):
    paths = review_paths(bundle, item_image)
    registry = Registry()
    local_harness.load_plugin('kpl_lab/sheet.py', registry)
    return registry.invoke('sheet', dict(paths=paths, out_path=str(dest), width=width))
