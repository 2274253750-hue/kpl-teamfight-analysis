"""Apply the user's local-harness visual model to timestamped KPL source frames."""
import argparse
import base64
import datetime as dt
import hashlib
import io
import json
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path
from xml.etree import ElementTree

from PIL import Image
import pymupdf

WORK = Path(__file__).resolve().parent
ROOT = WORK.parent
sys.path.insert(0, str(ROOT / "local-harness"))
from local_harness import OpenAIProvider

MODEL = "qwen3-vl:4b-instruct-q4_K_M"
ENDPOINT = "http://127.0.0.1:11434/v1"
FFMPEG = Path(r"C:\Users\22742\.codex\visualizations\2026\11\19\01a1f376-8f57-7bd1-88d0-fef3d9ee7863\kpl-render\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe")
if not FFMPEG.is_file():
    FFMPEG = next((WORK / "btools/imageio_ffmpeg/binaries").glob("ffmpeg*.exe"), None) or shutil.which("ffmpeg")
if not FFMPEG:
    raise RuntimeError("需要 FFmpeg 可执行程序。")
OUT = WORK / "model"
OUT.mkdir(exist_ok=True)

class JSONVisionProvider(OpenAIProvider):
    def _request(self, route, payload=None):
        if route == "chat/completions":
            payload = dict(payload, response_format={"type": "json_object"}, temperature=0, max_tokens=650)
        return super()._request(route, payload)


def run_case(case, pilot=False):
    provider = JSONVisionProvider(ENDPOINT, MODEL, timeout=300)
    with zipfile.ZipFile(next(ROOT.glob("*提示词.docx"))) as doc:
        xml = ElementTree.fromstring(doc.read("word/document.xml"))
        instructions = "\n".join("".join(p.itertext()) for p in xml.iter(
            "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"))
    with pymupdf.open(next(ROOT.glob("*简表.pdf"))) as pdf:
        methods = "\n".join(page.get_text() for page in pdf)
    if len(case.get("observations", [])) >= 8 and case.get("method") in methods.splitlines():
        method_lines = methods.splitlines()
        selected = method_lines.index(case["method"])
        methods = "\n".join(method_lines[selected:selected+2])
    result_id = "pilot" if pilot else f"{int(case['id']):02d}"
    obs = case.get("observations", [])
    candidate_times = sorted(set(float(o["t"]) for o in obs))
    if len(candidate_times) < 3:
        start, end = case["start"], case["end"]
        candidate_times = [float(start) + 0.05, 0.5 * (start + end), float(end) - 0.1]
    indices = sorted({0, (len(candidate_times)-1)//2, len(candidate_times)-1})
    stamps = [candidate_times[i] for i in indices]
    keep_keys = ["id", "source", "start", "end", "teams", "title", "question", "method", "reason", "steps"]
    evidence = {k: case[k] for k in keep_keys if k in case}
    evidence["observations"] = [{k:v for k,v in o.items() if k in ("clock","gold","kills","landmarks","note","result")} for o in obs]
    econ_file = WORK / "econ" / f"{int(case['id']):02d}.json"
    if econ_file.is_file():
        hud = json.loads(econ_file.read_text(encoding="utf-8-sig"))
        ordered = sorted([*obs, *hud],key=lambda row:row["t"])
        changes = []
        previous = None
        for row in ordered:
            gold = row["gold"]
            side = (gold[0] > gold[1]) - (gold[0] < gold[1]) if None not in gold else None
            key = (row.get("kills"), side)
            if previous != key:
                changes.append([row["t"],row["clock"],gold,row.get("kills")])
            previous = key
        evidence["补采顶栏发生击杀或经济领先方变化的首个读数（原片秒、局内时钟、经济k、击杀）"] = changes
    prompt = (
        "你是KPL官播团战分析员，下面是用户的完整制作提示词和指标表。你的工作是在导演的素材原帧、局内时间和观测记录基础上，"
        "核查现场攻守关系，校核或选出唯一一项简表方法，并提供短字幕。证据不足请写未知，不把顶部图标数字自动当作击杀，不推测个人视野。\n"
        + instructions.split("交付时随片填写")[0] + "\n指标简表\n" + methods + "\n逐帧记录\n"
        + json.dumps(evidence, ensure_ascii=False)
        + "\n配图为三个选帧的原片画面，按原片秒数顺序到达。读取队伍与活动地标，正确标明方向。"
        "只输出短小的JSON对象，字段 method（照抄方法原名，观测记录指定时请优先校验该方法）, "
        "question（单句攻守问题）, evidence（用一句字符串列出关键读数和时刻，最多60字，禁止输出嵌套对象或数组）, "
        "caption（最末帧依据，25字内具体攻守结论）, caveat（证据限制）。"
    )
    parts = []
    frame_log = []
    frames = []
    for ts in stamps:
        source = ROOT / "比赛回放选材" / case["source"]
        data = subprocess.check_output([str(FFMPEG), "-loglevel", "error", "-ss", str(ts),
            "-i", str(source), "-frames:v", "1", "-vf", "scale=768:-2", "-q:v", "3",
            "-f", "image2pipe", "-vcodec", "mjpeg", "-"])
        with Image.open(io.BytesIO(data)) as im:
            size = im.size
            frames.append(im.convert("RGB"))
        frame_log.append({"source_seconds":ts,"input_jpeg_sha256":hashlib.sha256(data).hexdigest(),"image_size":size})
    contact = Image.new("RGB", (frames[0].width, sum(f.height for f in frames)))
    top = 0
    for frame in frames:
        contact.paste(frame, (0,top))
        top += frame.height
    buffer = io.BytesIO()
    contact.save(buffer, "JPEG", quality=88)
    parts.append({"type":"image_url","image_url":{"url":"data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode()}})
    prompt += f"\n图中从上到下是原片秒数 {stamps}。"
    if obs:
        prompt += ("\n重点核对最新状态：最终的官播读数（优先于模糊图中文字）是 "
                   + json.dumps(evidence["observations"][-1],ensure_ascii=False)
                   + "。请根据最新可证实的变化回答本段问题。如果问何时反超或扳回，优先从补采顶栏找首次确认时钟，而不是较晚的抽样帧。")
    parts.append({"type":"text","text":prompt})
    start_request = dt.datetime.now().astimezone()
    raw = provider.complete([{"role":"user","content":parts}], [])["content"]
    finish_request = dt.datetime.now().astimezone()
    try:
        structured = json.loads(raw[raw.index("{"):raw.rindex("}")+1])
    except (ValueError, AttributeError):
        structured = None
    record = {"id":case["id"], "source":case["source"],"model":MODEL,"endpoint":ENDPOINT,
        "adapter":"local_harness.OpenAIProvider.complete", "started":start_request.isoformat(),
        "finished":finish_request.isoformat(), "duration_s":round((finish_request-start_request).total_seconds(),2),
        "frames":frame_log, "input_text":prompt, "raw_response":raw, "structured":structured}
    temp = OUT / f"{result_id}.partial"
    temp.write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding="utf-8")
    temp.replace(OUT / f"{result_id}.json")
    print(result_id, record["duration_s"], raw, flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--pilot",action="store_true")
    p.add_argument("--watch",action="store_true")
    p.add_argument("--id")
    args = p.parse_args()
    if args.pilot:
        run_case({"id":0,"source":next((ROOT/"比赛回放选材").glob("01*.mp4")).name,"start":0,"end":14},True)
        return
    while True:
        for source in sorted((WORK/"cases").glob("*.json")):
            if not source.stem.isnumeric() or args.id and int(source.stem)!=int(args.id):
                continue
            filename = OUT/f"{int(source.stem):02d}.json"
            if filename.exists() and not args.id: continue
            case = json.loads(source.read_text(encoding="utf-8-sig"))
            if not case.get("observations"): continue
            run_case(case)
        if not args.watch or len([p for p in OUT.glob("*.json") if p.stem.isnumeric()])>=13: break
        time.sleep(4)

if __name__ == "__main__":
    main()
