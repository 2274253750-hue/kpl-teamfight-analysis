"""Decode a delivered film and align its broadcast window to verified source frames."""
import argparse
import hashlib
import io
import json
import math
import re
import subprocess
from datetime import datetime
from pathlib import Path

import numpy as np
from PIL import Image
from source_pts import source_times, at_or_after, seek_displayed_frame

RUN = Path(__file__).resolve().parent
WORK = RUN.parent
ROOT = WORK.parent
FF = str(next((WORK / "btools/imageio_ffmpeg/binaries").glob("ffmpeg*.exe")))
OUTPUT = ROOT / "可视化分析结果" / "Astra-6.2-Ultra"
QA = RUN / "qa"
QA.mkdir(exist_ok=True)
GAME = (16,96,1344,756)
OLD_GAME = (25,105,1344,756)

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def shot(path, t, geometry=None):
    filters = ""
    if geometry:
        x,y,w,h=geometry
        filters=f"crop={w}:{h}:{x}:{y}:exact=1,"
    width = 448 if geometry else 1440
    data=subprocess.check_output([FF,"-v","error","-ss",str(t),"-i",str(path),"-an",
        "-frames:v","1","-vf",filters+f"scale={width}:-2","-c:v","png","-f","image2pipe","-"])
    return Image.open(io.BytesIO(data)).convert("RGB")

def mae(a,b):
    return round(float(np.abs(np.asarray(a,dtype=np.int16)-np.asarray(b,dtype=np.int16)).mean()),3)

def compare_panels(actual,expected):
    boxes={"model":(1378,15,1898,82),"economic":(1380,100,1900,392),
           "map":(1380,412,1900,753),"method":(20,868,778,1028),
           "caption":(798,868,1356,1028),"roster_or_method_notes":(1380,772,1900,1028)}
    out={}
    expected=expected.convert("RGB").resize(actual.size,Image.Resampling.LANCZOS)
    for key,box in boxes.items():
        xy=tuple(round(u*actual.width/1920) for u in box)
        out[key]=mae(actual.crop(xy),expected.crop(xy))
    return out

def audio_hash(file):
    raw=subprocess.check_output([FF,"-v","error","-i",str(file),"-map","0:a:0",
        "-c:a","copy","-f","streamhash","-hash","sha256","-"]).decode()
    return raw.strip().split("=")[-1]

def verify(num):
    k=f"{num:02d}"
    movie=next(OUTPUT.glob(k+"_*.mp4"))
    c=read(WORK/f"cases/{k}.json")
    pts=source_times(num)
    first_pts=at_or_after(pts,c["start"])
    end_pts=at_or_after(pts,c["end"])
    original=ROOT/"比赛回放选材"/c["source"]
    analysis=read(RUN/f"analysis/{k}.json")
    assert analysis["model"]=="gpt-6.2-astra" and analysis["effort"]=="ultra"
    assert analysis["method"]==c["method"] and analysis["source"]==c["source"]
    base=read(WORK/f"qa/{k}.media.json")
    old=ROOT/"可视化分析结果"/"4B"/read(WORK/f"labels/4B/{k}.json")["file"]
    info=subprocess.run([FF,"-hide_banner","-i",str(movie)],capture_output=True).stderr.decode("utf-8","replace")
    m=re.search(r"Duration: (\d+):(\d+):([\d.]+)",info)
    duration=int(m[1])*3600+int(m[2])*60+float(m[3])
    assert abs(duration-base["duration"])<.045 and re.search(r"Video: h264.*1920x1080.*25 fps",info) and "Audio: aac" in info
    run=subprocess.run([FF,"-v","error","-xerror","-threads","4","-nostats","-progress","pipe:1",
        "-i",str(movie),"-map","0:v","-map","0:a","-f","null","-"],capture_output=True,check=True)
    frames=int(re.findall(rb"frame=(\d+)",run.stdout)[-1])
    assert frames==base["frames"]
    # At every reference checkpoint, compare the action window with the previously
    # verified film at the same output instant. Recheck the hold against the source.
    points={round(float(p["export_sec"]),4) for p in read(WORK/f"qa/{k}.check.json")["checks"]}
    pivot=math.ceil((at_or_after(pts,analysis["turning_t"])-c["start"])*c["speed"]*25-1e-7)/25+.08
    points.update([0.12, round(pivot,4), round(duration-2,4)])
    layer_dir=RUN/f"layers/{k}"
    manifest=read(layer_dir/"manifest.json")
    events=manifest if isinstance(manifest,list) else manifest["events"]
    assert events[0]["frame"]==0
    assert [e["frame"] for e in events]==sorted({e["frame"] for e in events})
    for e in events:
        earliest=math.ceil((e["source_t"]-c["start"])*c["speed"]*25-1e-6)
        assert e["frame"]>=earliest,(k,"data appeared before its source frame",e)
        for key in ("latest_gold_t","latest_map_t","latest_analysis_t"):
            value=e.get(key)
            if isinstance(value,(float,int)):
                assert value<=e["source_t"]+1e-5,(k,key,e)
    errors=[]
    for t in sorted(points):
        observed=shot(movie,t,GAME)
        idx=math.ceil(t*25-1e-7)
        frozen = idx>=round((c["end"]-c["start"])*c["speed"]*25)
        control=shot(old,t,OLD_GAME if frozen else (24,104,1344,756))
        when = end_pts if frozen else max(first_pts,c["start"]+idx/(25*c["speed"]))
        seek,shown_pts=seek_displayed_frame(pts,when)
        size=(0,0,1280,720) if num<=3 else (0,0,1920,1080)
        direct=shot(original,seek,size)
        e=max((e for e in events if e["frame"]<=idx),key=lambda e:e["frame"])
        image_path=layer_dir/e["png"]
        with Image.open(image_path) as expected:
            diffs=compare_panels(shot(movie,t),expected)
        errors.append({"film_sec":t,"output_frame":idx,"layer":e["png"],"reference4b_mae_0_255":mae(observed,control),
                       "source_pts":shown_pts,"broadcast_mae_0_255":mae(observed,direct),"panels_mae_0_255":diffs})
    reference=shot(original,c["end"],(0,0,1280,720) if c["source"][:2] in ("01","02","03") else None)
    reference=reference.resize((448,252),Image.Resampling.LANCZOS)
    freeze=mae(shot(movie,duration-2,GAME),reference)
    for phase,t in [("open",.12),("pivot",pivot),("hold",duration-2)]:
        shot(movie,t).save(QA/f"{k}.{phase}.jpg",quality=95,subsampling=0)
    receipt={"id":num,"file":movie.name,"sha256":sha(movie),"bytes":movie.stat().st_size,
        "duration_s":duration,"frames":frames,"codec":"H.264 / 1920×1080 / 25 fps","audio":"AAC",
        "decoded":True,"verified_at":datetime.now().astimezone().isoformat(),"pivot_film_sec":round(pivot,4),
        "layers_in_evidence_order":len(events),
        "audio_sha256":audio_hash(movie),"reference_audio_sha256":audio_hash(old),
        "frame_alignments":errors,"freeze_source_mae_0_255":freeze}
    receipt["max_broadcast_mae_0_255"]=max(p["broadcast_mae_0_255"] for p in errors)
    receipt["max_panels_mae_0_255"]=max(max(p["panels_mae_0_255"].values()) for p in errors)
    (QA/f"{k}.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding="utf-8")
    print(k,duration,frames,"picture",receipt["max_broadcast_mae_0_255"],"freeze",freeze,
          "same AAC",receipt["audio_sha256"]==receipt["reference_audio_sha256"],flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("ids",type=int,nargs="+")
    for n in p.parse_args().ids:verify(n)
