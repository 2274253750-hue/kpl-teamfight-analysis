"""Match decoded 8B labels against a freshly typeset template, then rename safely."""
import concurrent.futures
import hashlib
import io
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
sys.path.insert(0, str(WORK))
import render_cases as r

DIR = (r.DEST / "8B").resolve()
OUT = HERE / "8B"
WIDTH, HEIGHT = 155, 32


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check(file):
    key, title = file.name.split("_", 1)
    old_title = title.removeprefix("Qwen3-VL-8B_")
    target = file.with_name(f"{key}_Qwen3-VL-8B_{old_title}")
    if file.resolve().parent != DIR or target.resolve().parent != DIR:
        raise RuntimeError("Path is outside 8B directory")
    if target.exists() and target != file:
        raise FileExistsError(target)
    media = json.loads((WORK/"8b"/"qa"/f"{key}.media.json").read_text(encoding="utf-8-sig"))
    before = digest(file)
    assert before == media["sha256"] and file.stat().st_size == media["bytes"],key
    template=Image.new("RGB",(WIDTH,HEIGHT),r.BG)
    r.label(ImageDraw.Draw(template),(4,6),"Qwen3-VL 8B",19,r.SOFT,"bold")
    ref = np.asarray(template.convert("L"),dtype=float)
    ref_mask = ref >= 110
    positions = [0.0,round(media["duration"]/2,2),round((media["frames"]-1)/25,2)]
    checks=[]
    for name,t in zip(["片头","中段","片尾"],positions):
        cmd=[r.FF,"-loglevel","error","-ss",str(t),"-i",str(file),"-an","-frames:v","1",
             "-vf",f"crop={WIDTH}:{HEIGHT}:348:16:exact=1","-f","image2pipe","-c:v","png","-"]
        data=subprocess.check_output(cmd)
        obs=np.asarray(Image.open(io.BytesIO(data)).convert("L"),dtype=float)
        obs_mask=obs>=110
        iou=float((ref_mask & obs_mask).sum()/(ref_mask | obs_mask).sum())
        contrast=float(obs[ref_mask].mean()-np.median(obs[~ref_mask]))
        assert iou>0.90 and contrast>110, (key,t,iou,contrast)
        checks.append({"时点":name,"成片秒":t,"标识":"Qwen3-VL 8B","文字像素交并比":round(iou,5),
                       "文字与背景亮度差":round(contrast,2),"通过":True})
    record=dict(id=int(key),file=target.name,source_file=f"{key}_{old_title}",sha256=before,
                bytes=file.stat().st_size,frames=media["frames"],duration=media["duration"])
    record["标识检查"]=checks
    return key,file,target,record


def main():
    files=sorted(DIR.glob("*.mp4"))
    assert len(files)==13 and [p.name[:2] for p in files]==[f"{i:02}" for i in range(1,14)]
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        checks=list(pool.map(check,files))
    OUT.mkdir(parents=True,exist_ok=True)
    for key,old,new,record in checks:
        if old!=new:
            old.rename(new)
        assert digest(new)==record["sha256"]
        receipt=OUT/f"{key}.json"
        tmp=receipt.with_suffix(".partial")
        tmp.write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding="utf-8")
        tmp.replace(receipt)
        print(key,new.name,flush=True)


if __name__=="__main__":
    main()
