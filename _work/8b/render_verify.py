"""Re-render the Qwen3-VL 8B repetition and verify its new MP4s."""
import argparse
import datetime
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

RUN = Path(__file__).resolve().parent
REFERENCE = RUN.parent
sys.path.insert(0, str(REFERENCE))
import render_cases as render

MODEL = "qwen3-vl:8b-instruct-q4_K_M"
REFERENCE_EXPORTS = render.DEST
render.WORK = RUN
render.DEST = REFERENCE_EXPORTS / "8B"
original_panel = render.panel


def panel_with_model(case, t, mini, final=False):
    panel = original_panel(case, t, mini, final)
    draw = ImageDraw.Draw(panel)
    render.label(draw, (352, 22), "Qwen3-VL 8B", 19, render.SOFT, "bold")
    return panel


render.panel = panel_with_model


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def source_case(key):
    case = read_json(REFERENCE / "cases" / f"{key}.json")
    case["review"] = read_json(RUN / "model" / f"{key}.review.json")
    receipt = read_json(RUN / "model" / f"{key}.json")
    assert receipt["model"] == MODEL and receipt["raw_response"], key
    assert case["review"]["caption"].strip(), key
    extra = read_json(REFERENCE / "econ" / f"{key}.json")
    case["economic"] = sorted(case["observations"] + extra, key=lambda obs: obs["t"])
    case["neutral_title"], case["neutral_question"] = read_json(REFERENCE / "titles.json")[str(case["id"])]
    if case["id"] == 9:
        case["animation_start"] = 504.314167
    correction = {
        2: ("13:01", "上海压进北京高地，经济领先扩大到1.3k。"),
        8: ("11:29", "11:23计数已升至3，11:25出现主宰击杀提示，此帧计数维持3。"),
    }.get(case["id"])
    if correction:
        point = next(o for o in case["observations"] if o["clock"] == correction[0])
        point["note"] = correction[1]
    snapshot = RUN / "cases" / f"{key}.json"
    snapshot.parent.mkdir(exist_ok=True)
    snapshot.write_text(json.dumps(case, ensure_ascii=False, indent=2), encoding="utf-8")
    return case


def at(mp4, t):
    data = subprocess.check_output([render.FF, "-loglevel", "error", "-ss", str(t), "-i", str(mp4),
                                    "-frames:v", "1", "-an", "-f", "image2pipe", "-c:v", "png", "-"])
    with Image.open(io.BytesIO(data)) as im:
        return im.convert("RGB")


def mae(a, b, rect):
    left = np.asarray(a.crop(rect), dtype=np.float32)
    right = np.asarray(b.crop(rect), dtype=np.float32)
    return round(float(np.abs(left - right).mean()), 3)


def verify(case, key):
    movie = next(render.DEST.glob(f"{key}_*.mp4"))
    prev = REFERENCE_EXPORTS / movie.name
    old_media = read_json(REFERENCE / "qa" / f"{key}.media.json")
    old_checks = read_json(REFERENCE / "qa" / f"{key}.check.json")
    assert sha(prev) == old_checks["sha256"] == old_media["sha256"], "reference changed"
    info = subprocess.run([render.FF, "-hide_banner", "-i", str(movie)], capture_output=True).stderr.decode("utf-8", "replace")
    duration = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info)
    duration_s = 3600 * int(duration[1]) + 60 * int(duration[2]) + float(duration[3])
    assert abs(duration_s - old_media["duration"]) < 0.04, key
    assert re.search(r"Video: h264.*1920x1080.*25 fps", info) and "Audio: aac" in info
    decode = subprocess.run([render.FF, "-nostats", "-progress", "pipe:1", "-loglevel", "error",
                             "-xerror", "-threads", "4", "-i", str(movie), "-map", "0:v:0", "-map", "0:a:0",
                             "-f", "null", "-"], capture_output=True, check=True)
    frames = int(re.findall(rb"frame=(\d+)", decode.stdout)[-1])
    assert frames == old_media["frames"]
    digest = sha(movie)
    assert digest != old_media["sha256"]
    media = dict(id=case["id"], file=movie.name, model=MODEL, duration=duration_s, frames=frames,
                 bytes=movie.stat().st_size, sha256=digest, video=old_media["video"],
                 audio=next(line.strip().split("Audio: ")[-1] for line in info.splitlines() if "Audio: " in line),
                 decoded=True, generated_at=datetime.datetime.now().astimezone().isoformat(),
                 caption=case["review"]["caption"], reference_sha256=old_media["sha256"])
    checks = []
    for checkpoint in old_checks["checks"]:
        t = checkpoint["export_sec"]
        shown, compared = at(movie, t), at(prev, t)
        deltas = {name: mae(shown, compared, rect) for name, rect in [
            ("broadcast", (25, 105, 1369, 861)), ("economic", (1392, 104, 1897, 389)),
            ("method", (24, 878, 805, 1057)), ("map", (1392, 402, 1897, 749)),
            ("personal", (1392, 762, 1897, 1057))]}
        assert max(deltas.values()) < 4.0, (key, t, deltas)
        checks.append(dict(checkpoint, mean_abs_rgb_difference=deltas))
    pts = max(x for x in (RUN / "render" / key).glob("panel*.png"))
    expected = Image.open(pts).convert("RGB")
    sample = at(movie, duration_s - 3)
    caption_area = (820, 891, 1364, 1051)
    final_qa = dict(export_sec=duration_s - 3,
                    caption_mae=mae(sample, expected, caption_area),
                    model_header_mae=mae(sample, expected, (345, 15, 550, 51)))
    assert max(final_qa["caption_mae"], final_qa["model_header_mae"]) < 8, (key, final_qa)
    sample.save(RUN / "qa" / f"{key}.final.jpg", quality=92)
    verification = dict(id=case["id"], file=movie.name, sha256=digest, checks=checks,
                        source_of_expected_readings=str(old_checks["file"]),
                        method="在核对过源帧的4B参照上，对齐成片时码后逐项比较官播、经济、方法、地图和个人榜面板的RGB平均绝对差。8B片尾字幕及模型标记与本轮渲染图单独比较。",
                        expected_caption=case["review"]["caption"], final=final_qa, passed=True)
    for name, data in [("check", verification), ("media", media)]:
        dest = RUN / "qa" / f"{key}.{name}.json"
        tmp = dest.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, dest)
    print(key, duration_s, frames, len(checks), final_qa, flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("ids", type=int, nargs="*", default=list(range(1, 14)))
    p.add_argument("--watch", action="store_true")
    p.add_argument("--verify-only", action="store_true")
    args = p.parse_args()
    render.DEST.mkdir(parents=True, exist_ok=True)
    (RUN / "qa").mkdir(parents=True, exist_ok=True)
    remaining = list(args.ids)
    while remaining:
        for n in remaining.copy():
            key = f"{n:02d}"
            review = RUN / "model" / f"{key}.review.json"
            receipt = RUN / "model" / f"{key}.json"
            if not review.exists() or not receipt.exists():
                if args.watch:
                    continue
                raise FileNotFoundError(review)
            case = source_case(key)
            verified = RUN / "qa" / f"{key}.media.json"
            if args.watch and verified.exists() and verified.stat().st_mtime >= review.stat().st_mtime:
                remaining.remove(n)
                continue
            if not args.verify_only:
                render.render(case)
            verify(case, key)
            remaining.remove(n)
        if remaining:
            time.sleep(2)


if __name__ == "__main__":
    main()
