from PIL import Image
import numpy as np
import json

def control(wrong_sheet, out_dir):
    arr = np.array(Image.open(wrong_sheet).convert('RGB'))
    original = arr.copy()
    mask = np.zeros(arr.shape[:2], dtype=bool)
    height = arr.shape[0]
    for offset in range(0, height, 284):
        for x0, x1 in [(165, 238), (396, 497)]:
            y0 = offset + 63
            y1 = min(height, offset + 101)
            if y0 < y1:
                mask[y0:y1, x0:x1] = True
    arr[mask] = 0
    assert np.all(arr[mask] == 0) and np.array_equal(arr[~mask], original[~mask])
    # 保存PNG
    Image.fromarray(arr).save(f"{out_dir}/masked.png")
    # 保存JSON
    json_data = {
        "width": arr.shape[1],
        "height": arr.shape[0],
        "src SHA": "sha256(原始文件)",
        "file SHA": "sha256(当前文件)",
        "rects": [
            {"x0": 165, "x1": 238, "y0": offset + 63, "y1": offset + 101} for offset in range(0, height, 284) for x0, x1 in [(165, 238)]
        ] + [
            {"x0": 396, "x1": 497, "y0": offset + 63, "y1": offset + 101} for offset in range(0, height, 284) for x0, x1 in [(396, 497)]
        ]
    }
    with open(f"{out_dir}/mask.json", "w") as f:
        json.dump(json_data, f)
    # 回读确认
    loaded = np.array(Image.open(f"{out_dir}/masked.png").convert('RGB'))
    assert np.all(loaded[mask] == 0) and np.array_equal(loaded[~mask], original[~mask])
