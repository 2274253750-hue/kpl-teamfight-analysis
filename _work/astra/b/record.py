import json
from pathlib import Path

root = Path("_work")
def save(n, title, question, reason, steps, rows, conclusion, turning, audit, extra=None, direct=None, evidence_frames=None):
    case = json.loads((root/f"cases/{n:02}.json").read_text(encoding="utf-8"))
    base = {o["t"]:o for o in case["observations"]}
    additional = {o["t"]:o for o in json.loads((root/f"econ/{n:02}.json").read_text(encoding="utf-8"))}
    additional.update(direct or {})
    extra = extra or {}
    observations, frames = [], []
    for t,stage,note,result,values,evidence in rows:
        orig = base.get(t,additional.get(t))
        item = dict(t=t,clock=orig["clock"],stage=stage,note=note,result=result,values=values)
        if t not in base or t in extra:
            zones, landmarks = extra[t]
            item.update(gold=orig["gold"],kills=orig["kills"],zones=zones,landmarks=landmarks)
        assert len(note)<=40 and len(result)<=38,(n,t,len(note),len(result))
        observations.append(item)
        p = root/f"astra/b/{n:02}-{t}.jpg" if "image" not in orig else root/"astra/b"/orig["image"]
        assert p.is_file()
        frames.append(dict(t=t,clock=orig["clock"],evidence=evidence,path=p.as_posix()))
    if evidence_frames:
        frames.extend(evidence_frames)
        frames.sort(key=lambda row: row["t"])
    assert set(base).issubset(row["t"] for row in observations) and len(conclusion)<=55
    data = dict(id=n,source=case["source"],model="gpt-6.2-astra",effort="ultra",title=title,
                question=question,method=case["method"],reason=reason,steps=steps,
                observations=observations,conclusion=conclusion,turning_t=turning,audit=audit,frames=frames)
    dest = root/f"astra/analysis/{n:02}.json"
    dest.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
