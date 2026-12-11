#!/usr/bin/env python
# -*- coding: utf-8 -*-
import json
import sys
import os
from kpl_lab.evidence_times import times
from local_harness import Registry, load_plugin

r = Registry()
load_plugin('kpl_lab/frame_tools.py', r)  # 👈 关键：注册正确文件路径

# 片号列表和区域列表
scenarios = [
    ("01", "top_quarter"),
    ("01", "minimap"),
    ("02", "top_quarter"),
    ("02", "minimap"),
    ("03", "top_quarter"),
    ("03", "minimap"),
    ("07", "top_quarter"),
    ("07", "minimap"),
    ("08", "top_quarter"),
    ("08", "minimap"),
    ("09", "top_quarter"),
    ("09", "minimap"),
]

# 输出目录前缀
out_dir = "qwen_experiment/evidence"

# 确保目录存在
for scenario in scenarios:
    n, region = scenario
    os.makedirs(os.path.join(out_dir, n, region), exist_ok=True)

# 批量执行
for n, region in scenarios:
    print(f"正在处理片号 {n}, 区域 {region}...")
    rows = [json.loads(r.invoke('extract_frame', dict(case=int(n), second=t, region=region))) for t in times(n)]

    out_path = os.path.join(out_dir, n, region, "evidence.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
    print(f"✅ 输出已保存至: {out_path}")

print("🎉 所有取帧任务完成！")
