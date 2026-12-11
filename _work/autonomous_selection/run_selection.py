"""Freeze identical neutral KPL inputs and collect one local selection per model and clip."""
import argparse
import base64
import datetime as dt
import hashlib
import json
import msvcrt
import os
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

import pymupdf

WORK = Path(__file__).resolve().parent
ROOT = WORK.parent.parent
OUTPUT = ROOT / "纯净harness构建成绩" / "自主选法"
COMMON = OUTPUT / "共同输入"
sys.path.insert(0, str(ROOT / "_work" / "8b"))
from replay_inputs import ENDPOINT, JSONVisionProvider, restore_frames
from local_harness.provider import ModelError

MODELS = {"4B": "qwen3-vl:4b-instruct-q4_K_M", "8B": "qwen3-vl:8b-instruct-q4_K_M"}
PARAMS = {"temperature": 0, "max_tokens": 650, "response_format": {"type": "json_object"}}
IDS = [f"{n:02d}" for n in range(1, 14)]
TIMEOUT = 600


def read_json(path):
    return json.loads(path.read_text("utf-8-sig"))


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def freeze(path, data):
    """Publish complete files without replacing an existing document or response."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Frozen file differs: {path}")
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".partial", delete=False) as f:
        temp = Path(f.name)
        f.write(data)
    try:
        try:
            # Windows rename is atomic and refuses to overwrite an existing path.
            os.rename(temp, path)
        except FileExistsError:
            if path.read_bytes() != data:
                raise ValueError(f"Conflicting publication: {path}") from None
    finally:
        temp.unlink(missing_ok=True)


def now():
    return dt.datetime.now().astimezone()


def load_methods():
    pdf = ROOT / "KPL官播局势分析指标简表.pdf"
    with pymupdf.open(pdf) as doc:
        lines = [line.strip() for page in doc for line in page.get_text().splitlines() if line.strip()]
    assert lines[1:3] == ["指标", "解释"] and len(lines[3:]) == 54
    pairs = list(zip(lines[3::2], lines[4::2]))
    assert len({name for name, _ in pairs}) == 27
    return pairs, sha(pdf.read_bytes())


def build_prompt(case, methods, frames):
    observations = case["observations"]
    if not observations:
        raise ValueError("No source observations")
    blocked = {"method", "reason", "steps", "result", "results", "conclusion", "title",
               "caption", "question", "raw_response", "source", "filename"}
    for row in observations:
        if blocked.intersection(row) or not {"clock", "source_seconds"}.issubset(row):
            raise ValueError(f"Invalid observation keys: {list(row)}")
    raw = json.dumps(observations, ensure_ascii=False)
    if any(name in raw for name, meaning in methods):
        raise ValueError("An observation contains a method label")
    team_order = "、".join(case["teams"])
    clocks = "、".join(str(frame["source_seconds"]) for frame in frames)
    entries = "\n".join(f"{name}｜{meaning}" for name, meaning in methods)
    return (
        "请根据本段官播画面、原始观测及攻守问题，自行从完整指标简表中选出最适合的一项二次处理方法。"
        "按官播可核对的证据作答。\n"
        f"攻守问题\n{case['question']}\n"
        f"原始观测\n队伍排列为{team_order}。双队数字按此顺序列出。clock 是局内钟，source_seconds 是原片秒数，"
        "gold_k 是顶栏团队经济（千金币），hero_kills 是顶栏累计英雄击杀。"
        f"三幅官播画面自上而下取自原片第 {clocks} 秒。\n{raw}\n"
        f"指标简表（方法原名｜含义）\n{entries}\n"
        "只输出一个简短的 JSON 对象。method 填一项所选方法的简表原名，reason 用一句话说明为何适合本段问题，"
        "evidence 用一句话列出该方法可用的局内时刻与原始证据，limit 写证据边界。四个字段均填字符串。"
    )


def prepare():
    methods, pdf_sha = load_methods()
    cases = read_json(WORK / "observations.json")
    if set(cases) != set(IDS):
        raise ValueError("Expected clips 01 through 13")
    for ident in IDS:
        a = read_json(ROOT / "_work" / "model" / f"{ident}.json")
        b = read_json(ROOT / "_work" / "8b" / "model" / f"{ident}.json")
        frames = a["frames"]
        if len(frames) != 3 or not all(
            all(row[k] == replay[k] for k in row) for row, replay in zip(frames, b["frames"], strict=True)
        ):
            raise ValueError(f"{ident}: prior submissions disagree on source frames")
        image = COMMON / f"{ident}.jpg"
        if not image.exists():
            contact, _ = restore_frames(ROOT / "比赛回放选材" / a["source"], frames)
            if sha(contact) != b["input_montage_sha256"]:
                raise ValueError(f"{ident}: montage digest differs from original submission")
            freeze(image, contact)
        montage_sha = sha(image.read_bytes())
        if montage_sha != b["input_montage_sha256"]:
            raise ValueError(f"{ident}: shared montage changed")
        prompt = build_prompt(cases[ident], methods, frames)
        freeze(COMMON / f"{ident}.json", json_bytes({
            "id": ident, "question": cases[ident]["question"], "input_text": prompt,
            "prompt_sha256": sha(prompt.encode("utf-8")), "image": image.name,
            "input_montage_sha256": montage_sha, "frames": frames, "method_count": len(methods),
            "source_pdf_sha256": pdf_sha,
        }))
    print("PREPARED 13 shared prompts and 13 verified three-frame images", flush=True)


class RecordingProvider(JSONVisionProvider):
    def _request(self, route, payload=None):
        data = super()._request(route, payload)
        if route == "chat/completions":
            self.response = data
        return data


@contextmanager
def model_lock(group):
    # A process exit releases the byte-range lock, including on interrupted resumes.
    with (WORK / f"{group}.lock").open("a+b") as lock:
        if lock.tell() == 0:
            lock.write(b"0")
            lock.flush()
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            yield
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


def request_one(group, provider, ident):
    common_path = COMMON / f"{ident}.json"
    if not common_path.exists():
        raise FileNotFoundError("Freeze all shared inputs with --prepare first")
    common = read_json(common_path)
    prompt = common["input_text"]
    image = (COMMON / common["image"]).read_bytes()
    if sha(prompt.encode("utf-8")) != common["prompt_sha256"] or sha(image) != common["input_montage_sha256"]:
        raise ValueError(f"{ident}: shared input integrity mismatch")
    dest = OUTPUT / group / f"{ident}.json"
    refs = {"id": ident, "model": MODELS[group], "prompt_sha256": common["prompt_sha256"],
            "input_montage_sha256": common["input_montage_sha256"]}
    if dest.exists():
        old = read_json(dest)
        if any(old.get(k) != v for k, v in refs.items()) or "raw_response" not in old:
            raise ValueError(f"Existing reply has different inputs: {dest}")
        print("SKIP", group, ident, flush=True)
        return
    image_url = "data:image/jpeg;base64," + base64.b64encode(image).decode("ascii")
    parts = [{"type": "image_url", "image_url": {"url": image_url}}, {"type": "text", "text": prompt}]
    attempts = []
    for n in range(1, 4):
        started = now()
        print("REQUEST", group, ident, n, started.isoformat(), flush=True)
        provider.response = None
        try:
            raw = provider.complete([{"role": "user", "content": parts}], [])["content"]
        except ModelError as exc:
            if provider.response is not None:
                # A returned response, even a truncated or empty selection, is final.
                choices = provider.response.get("choices") or []
                first = choices[0] if choices and isinstance(choices[0], dict) else {}
                raw = (first.get("message") or {}).get("content")
                attempts.append({"attempt": n, "returned_with_adapter_error": str(exc)})
            else:
                attempts.append({"attempt": n, "started": started.isoformat(), "error": str(exc)})
                fail = OUTPUT / group / "调用异常" / (ident + "-" + started.strftime("%Y%m%dT%H%M%S%f") + ".json")
                freeze(fail, json_bytes({**refs, **attempts[-1]}))
                if n == 3:
                    raise
                time.sleep(2*n)
                continue
        finished = now()
        try:
            parsed = json.loads(raw) if isinstance(raw, str) else None
        except ValueError:
            parsed = None
        srv = provider.response
        choices = srv.get("choices") or []
        first = choices[0] if choices and isinstance(choices[0], dict) else {}
        freeze(dest, json_bytes({
            **refs, "round": "自主选法", "endpoint": ENDPOINT, "adapter": "local_harness.OpenAIProvider.complete",
            "plugins": [], "skills": [], "tools": [], "request_options": PARAMS, "timeout_s": TIMEOUT,
            "shared_input": "../共同输入/" + ident + ".json", "role": "user",
            "content_order": ["image_url", "text"], "started": started.isoformat(), "finished": finished.isoformat(),
            "duration_s": round((finished-started).total_seconds(), 3), "attempt": n, "attempt_log": attempts,
            "server_model": srv.get("model"), "server_id": srv.get("id"), "finish_reason": first.get("finish_reason"),
            "usage": srv.get("usage"), "raw_response": raw, "structured": parsed,
        }))
        print("SAVED", group, ident, json.dumps(parsed.get("method") if isinstance(parsed, dict) else None,
                                                ensure_ascii=False), finished.isoformat(), flush=True)
        return


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--prepare", action="store_true")
    action.add_argument("--model", choices=[*MODELS, "all"])
    args = parser.parse_args()
    if args.prepare:
        prepare()
        return
    for group in MODELS if args.model == "all" else [args.model]:
        with model_lock(group):
            provider = RecordingProvider(ENDPOINT, MODELS[group], timeout=TIMEOUT)
            for ident in IDS:
                request_one(group, provider, ident)


if __name__ == "__main__":
    main()
