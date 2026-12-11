"""Map decoded frame content back to its lossless overlay for exact transcription."""
from pathlib import Path
import json
import re
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import numpy as np
from v_extract_a import WORK,read,D

regions={'econ':(1400,118,1890,208),'map':(1411,468,1890,746),'method':(40,888,799,1039),'note':(816,886,1363,1043),'roster':(1404,781,1890,1049),'reason':(750,7,1364,100)}

def crop(im,box):
    clip=im.crop(box)
    return np.asarray(clip.resize((max(1,clip.width//3),max(1,clip.height//3))),dtype=np.int16)

def run(args):
    n,v=args
    k=f'{n:02}'; base=WORK/('8b' if v=='8B' else '')
    layers=base/f'render/{k}'
    samples=D/k/v
    fs=read(samples/'samples.json')['samples']
    templates={key:[] for key in regions}
    for p in sorted(layers.glob('panel*.png')):
        with Image.open(p) as im:
            im=im.convert('RGB')
            for key,box in regions.items(): templates[key].append(crop(im,box))
    grids={key:np.stack(array) for key,array in templates.items()}
    concat=(layers/'panels.ffconcat').read_text()
    durations=[int(round(float(x)*25)) for x in re.findall(r'duration ([0-9.]+)',concat)]
    starts=[0]
    for d in durations[:-1]:starts.append(starts[-1]+d)
    assert len(starts)==len(next(iter(grids.values())))
    c=read(WORK/f'cases/{k}.json'); readings=c['observations']+read(WORK/f'econ/{k}.json')
    nominal=sorted(set([c['start'],c['end']]+[r['t'] for r in c['rosters']]+[o['t'] for o in readings]+([504.314167] if n==9 else [])))
    candidate_ts={s:c['start']+s/50 for s in starts}
    for t in nominal:
        ft=__import__('math').ceil((t-c['start'])*50-1e-7)
        if ft in candidate_ts: candidate_ts[ft]=t
    result={}
    for s in fs:
        with Image.open(samples/f'{s:04}.jpg') as im:
            im=im.convert('RGB')
            vals={}
            for key,box in regions.items():
                delta=np.abs(grids[key]-crop(im,box)).mean(axis=(1,2,3))
                nominal_idx=max(i for i,b in enumerate(starts) if b<=s)
                best=int(np.argmin(delta))
                # Assign nearest nominal among equivalent identical target regions.
                eqs=np.where(np.abs(delta-delta[best])<.00001)[0]
                near=int(min(eqs,key=lambda i:abs(i-nominal_idx)))
                vals[key]={'layer':near,'ts':candidate_ts[starts[near]],'mae':round(float(delta[near]),2)}
            result[s]=vals
    (samples/'matches.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8')
    return (k,v,len(fs),max(y['mae'] for t in result.values() for y in t.values()))

if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:
        for r in pool.map(run,[(n,v) for n in range(1,14) for v in ('4B','8B')]):
            print(*r,flush=True)
