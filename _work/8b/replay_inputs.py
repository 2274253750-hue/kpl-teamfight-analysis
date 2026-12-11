"""Reissue the recorded 4B inputs through local-harness with the 8B vision model."""
import base64
import datetime as dt
import hashlib
import http.client
import io
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

RUN = Path(__file__).resolve().parent
WORK = RUN.parent
ROOT = WORK.parent
sys.path.insert(0, str(WORK))
from run_local_analysis import ENDPOINT, FFMPEG, JSONVisionProvider

MODEL = "qwen3-vl:8b-instruct-q4_K_M"
OUTPUT = RUN / "model"


def write(path, data):
    tmp = path.with_suffix(".partial")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def metadata():
    client = http.client.HTTPConnection("127.0.0.1", 11434, timeout=30)
    try:
        client.request("POST", "/api/show", json.dumps({"model": MODEL}),
                       {"Content-Type": "application/json"})
        response = client.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Model metadata lookup returned {response.status}")
        meta = json.loads(response.read())
        if "vision" not in meta["capabilities"]:
            raise RuntimeError("Model lacks image input capability")
        write(RUN / "model-info.json", {
            "model": MODEL, "endpoint": ENDPOINT, "details": meta["details"],
            "capabilities": meta["capabilities"],
            "parameter_count": meta["model_info"]["general.parameter_count"],
            "projector_parameter_count": meta.get("projector_info", {}).get("general.parameter_count"),
            "local_harness_plugins": [], "local_harness_skills": [], "tools": [],
            "temperature": 0, "max_tokens": 650, "response_format": {"type": "json_object"},
        })
    finally:
        client.close()


def restore_frames(source, records):
    images, checked = [], []
    for row in records:
        data = subprocess.check_output([str(FFMPEG), "-loglevel", "error", "-ss",
            str(row["source_seconds"]), "-i", str(source), "-frames:v", "1",
            "-vf", "scale=768:-2", "-q:v", "3", "-f", "image2pipe", "-vcodec", "mjpeg", "-"])
        checksum = hashlib.sha256(data).hexdigest()
        if checksum != row["input_jpeg_sha256"]:
            raise RuntimeError(f"Source frame hash mismatch: {source.name}, {row['source_seconds']}")
        with Image.open(io.BytesIO(data)) as image:
            images.append(image.convert("RGB"))
        checked.append(dict(row, matches_4b=True))
    strip = Image.new("RGB", (images[0].width, sum(image.height for image in images)))
    top = 0
    for image in images:
        strip.paste(image, (0, top))
        top += image.height
    buf = io.BytesIO()
    strip.save(buf, "JPEG", quality=88)
    return buf.getvalue(), checked


def rerun(path, provider):
    dest = OUTPUT / path.name
    if dest.is_file():
        return
    old = json.loads(path.read_text(encoding="utf-8-sig"))
    prompt = old["input_text"]
    jpeg, checked = restore_frames(ROOT / "比赛回放选材" / old["source"], old["frames"])
    parts = [{"type": "image_url", "image_url": {
        "url": "data:image/jpeg;base64," + base64.b64encode(jpeg).decode("ascii")}},
        {"type": "text", "text": prompt}]
    started = dt.datetime.now().astimezone()
    raw = provider.complete([{"role": "user", "content": parts}], [])["content"]
    finished = dt.datetime.now().astimezone()
    try:
        obj = json.loads(raw[raw.index("{"):raw.rindex("}")+1])
    except (ValueError, TypeError):
        obj = None
    write(dest, {"id": old["id"], "source": old["source"], "model": MODEL,
        "endpoint": ENDPOINT, "adapter": "local_harness.OpenAIProvider.complete",
        "plugins": [], "skills": [], "tools": [], "started": started.isoformat(),
        "finished": finished.isoformat(), "duration_s": round((finished-started).total_seconds(), 2),
        "input_text": prompt, "input_text_matches_4b": True,
        "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
        "frames": checked, "input_montage_sha256": hashlib.sha256(jpeg).hexdigest(),
        "raw_response": raw, "structured": obj})
    print(path.stem, finished.isoformat(), "parsed" if obj else "non-JSON", flush=True)


if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)
    metadata()
    provider = JSONVisionProvider(ENDPOINT, MODEL, timeout=600)
    for path in sorted((WORK / "model").glob("[0-9][0-9].json")):
        rerun(path, provider)
