"""Mark all frames of the archived 4B composition and retain its exact AAC stream."""
import hashlib
import io
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

RUN = Path(__file__).resolve().parent
WORK = RUN.parent
ROOT = WORK.parent
sys.path.insert(0, str(WORK))
import render_cases as layout

FF = layout.FF
DEST = ROOT / "可视化分析结果" / "4B"
QA = RUN / "4B"
LABEL = "Qwen3-VL 4B"
LABEL_BOX = (348, 16, 510, 50)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def hash_file(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def frame(file, time):
    buf = subprocess.check_output([FF, "-loglevel", "error", "-ss", str(time), "-i", str(file),
                                   "-an", "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"])
    return Image.open(io.BytesIO(buf)).convert("RGB")


def stream_hash(file):
    args = [FF, "-v", "error", "-i", str(file), "-map", "0:a:0", "-c", "copy",
            "-f", "streamhash", "-hash", "sha256", "-"]
    return subprocess.check_output(args).decode().strip().split("=")[-1]


def label_panels(key):
    old = WORK / "render" / key
    new = RUN / "render_4b" / key
    new.mkdir(parents=True, exist_ok=True)
    manifest = old / "panels.ffconcat"
    names = set(re.findall(r"^file (panel\d+\.png)$", manifest.read_text(encoding="ascii"), re.M))
    assert names
    for name in sorted(names):
        im = Image.open(old / name).convert("RGB")
        layout.label(ImageDraw.Draw(im), (352, 22), LABEL, 19, layout.SOFT, "bold")
        im.save(new / name)
    shutil.copyfile(manifest, new / "panels.ffconcat")
    return new


def recompose(c, old, folder, movie):
    src = ROOT / "比赛回放选材" / c["source"]
    speed = c.get("speed", 2)
    duration = (c["end"] - c["start"]) * speed
    hold = 6
    filters = (f"[0:v]trim=duration={duration/speed:.6f},setpts={speed}*(PTS-STARTPTS),"
               f"{layout.game_crop(c)}scale=1344:756:flags=lanczos,setsar=1,fps=25,"
               f"tpad=stop_mode=clone:stop_duration={hold+.3}[game];"
               f"[1:v]fps=25,format=yuv420p[base];"
               f"[base][game]overlay=25:105:enable='lt(t,{duration:.6f})',format=yuv420p[v]")
    tmp = folder / "new-4b.mp4"
    args = [FF,"-y","-hide_banner","-loglevel","error","-ss",str(c["start"]),"-i",str(src),
            "-f","concat","-safe","0","-i",str(folder/"panels.ffconcat"),"-i",str(old),
            "-filter_complex_threads","3","-filter_complex",filters,"-map","[v]","-map","2:a:0",
            "-t",f"{duration+hold:.3f}","-c:v","libx264","-threads","6","-preset","veryfast","-crf","18",
            "-c:a","copy","-movflags","+faststart",str(tmp)]
    subprocess.run(args, check=True)
    return tmp


def verify(file, old, old_media, key, folder):
    info = subprocess.run([FF, "-hide_banner", "-i", str(file)], capture_output=True).stderr.decode("utf8","replace")
    duration = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info)
    seconds = float(duration[3]) + int(duration[2])*60 + int(duration[1])*3600
    assert abs(seconds-old_media["duration"]) < .04 and re.search("Video: h264.*1920x1080.*25 fps",info)
    assert "Audio: aac" in info
    decode = subprocess.check_output([FF,"-v","error","-xerror","-threads","4","-progress","pipe:1","-nostats",
                                      "-i",str(file),"-map","0:v:0","-map","0:a:0","-f","null","-"])
    frames = int(re.findall(rb"frame=(\d+)",decode)[-1])
    assert frames == old_media["frames"]
    old_audio, new_audio = stream_hash(old), stream_hash(file)
    assert old_audio == new_audio, (key,"AAC",old_audio,new_audio)
    l,t,r,b = LABEL_BOX
    pixels = subprocess.check_output([FF,"-v","error","-threads","4","-i",str(file),"-an","-vf",
                                      f"crop={r-l}:{b-t}:{l}:{t}","-pix_fmt","rgb24","-f","rawvideo","-"])
    actual = np.frombuffer(pixels,np.uint8).reshape(-1,b-t,r-l,3)
    ref = np.asarray(Image.open(folder/"panel000.png").convert("RGB").crop(LABEL_BOX),dtype=np.int16)
    worst = max(float(np.abs(batch.astype(np.int16)-ref).mean(axis=(1,2,3)).max())
                for batch in np.array_split(actual, math.ceil(len(actual)/100)))
    assert len(actual)==frames and worst<8,(key,worst,len(actual))
    checkpoints = read_json(WORK/"qa"/f"{key}.check.json")["checks"]
    offsets = sorted({p["export_sec"] for p in checkpoints} | {0.,seconds-3})
    comparisons = []
    for offset in offsets:
        new, before = frame(file,offset), frame(old,offset)
        err = {}
        for name, rect in [("broadcast",(25,105,1369,861)),("analysis",(24,878,1371,1057)),
                           ("economy_map_roster",(1392,104,1897,1057))]:
            a = np.asarray(new.crop(rect),dtype=np.int16)
            b = np.asarray(before.crop(rect),dtype=np.int16)
            err[name] = round(float(np.abs(a-b).mean()),3)
        assert max(err.values())<4,(key,offset,err)
        comparisons.append(dict(export_sec=offset,region_mean_abs_rgb=err))
    return dict(duration=seconds,frames=frames,model="qwen3-vl:4b-instruct-q4_K_M",label=LABEL,
                bytes=file.stat().st_size,sha256=hash_file(file),source_file=old.name,source_sha256=old_media["sha256"],
                audio_stream_sha256=old_audio,audio_packets_equal=True,decoded=True,label_frames=len(actual),
                label_max_mean_abs_rgb=round(worst,3),verified_frames=comparisons)


def process(n):
    key = f"{n:02d}"
    c = read_json(WORK/"cases"/f"{key}.json")
    media = read_json(WORK/"qa"/f"{key}.media.json")
    old = ROOT/"可视化分析结果"/media["file"]
    if not old.is_file():
        old = WORK/"archive_4b"/media["file"]
    assert hash_file(old)==media["sha256"]
    movie = DEST / (key+"_Qwen3-VL-4B_"+old.name.split("_",1)[1])
    record = QA/f"{key}.json"
    if record.exists() and movie.exists() and hash_file(movie)==read_json(record)["sha256"]:
        return
    folder = label_panels(key)
    tmp = recompose(c,old,folder,movie)
    result = verify(tmp,old,media,key,folder)
    result.update(id=n,file=movie.name)
    tmp.replace(movie)
    tmp_json = record.with_suffix(".partial")
    tmp_json.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    tmp_json.replace(record)
    print(key,result["frames"],"frames",result["label_max_mean_abs_rgb"],"label MAE",flush=True)


if __name__ == "__main__":
    DEST.mkdir(exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    for n in (map(int,sys.argv[1:]) if sys.argv[1:] else range(1,14)):
        process(n)
