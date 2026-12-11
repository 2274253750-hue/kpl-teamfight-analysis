from PIL import Image
from pathlib import Path
from local_harness import Registry, load_plugin
from kpl_lab.sheet import sheet  # 假设 sheet 已在本地可导入，或由 harness 管理

def make(frame_paths, label, out_dir):
    out_dir = Path(out_dir)
    out_path = out_dir / 'sheet'
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / 'frames').mkdir(parents=True, exist_ok=True)
    
    crop_coords = {
        'V1': (1392, 104, 1896, 388),
        'V2': (1392, 762, 1896, 1056),
        'V4': (1392, 402, 1896, 748),
        'V5': (24, 878, 1370, 1056),
    }
    
    cropped_paths = []
    for fp in frame_paths:
        img = Image.open(fp)
        if label in crop_coords:
            x1, y1, x2, y2 = crop_coords[label]
            cropped = img.crop((x1, y1, x2, y2))
            out_file = Path(out_dir) / 'frames' / Path(fp).name
            cropped.save(out_file)
            cropped_paths.append(str(out_file))
        else:
            # V3, V6, V7 保持全画面
            cropped_paths.append(fp)
    
    r = Registry()
    load_plugin('kpl_lab/sheet.py', r)
    return r.invoke('sheet', dict(paths=cropped_paths, out_path=str(out_path), width=504 if label in ('V1','V2','V4') else 768))

def register(r):
    r.add_tool('review_pixels','Crop actual rendered frames',{'type':'object'},make)
