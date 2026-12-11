import os
import json
from pathlib import Path
import kpl_lab
from kpl_lab.targets import wanted
from kpl_lab.locate import locate
from kpl_lab.material import load_case
from kpl_lab.crop_review import review_pixels
from kpl_lab.registry import Registry

def make_one(n, qa_dir, label, out_root):
    card = json.loads(Path("../_work/grading/cards.json").read_text(encoding="utf-8-sig"))[n]
    case = load_case(n, "auto", "4b")
    wanted_targets = wanted(case, card, label)
    frame_paths = locate(qa_dir, wanted_targets, seconds=True)
    r = Registry()
    review_pixels(frame_paths, label, out_root, r)
    out_dir = os.path.join(out_root, f"{label}_{n}")
    os.makedirs(out_dir, exist_ok=True)
    return out_dir
