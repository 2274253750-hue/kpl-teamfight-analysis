import sys
import json
import os
import time
from hashlib import sha256
from qwen_experiment.source_variant import apply
from qwen_experiment.baseline_v1 import run_render
from local_harness import Registry, load_plugin
import kpl_lab.evidence_times

def main():
    size, mode, n, region = sys.argv[1:]
    t_list = kpl_lab.evidence_times.times(int(n))
    config_left = "left_arm"
    config_right = "right_arm"
    evidence_path = f"evidence_{n}.json"
    skills = []

    # 左臂
    evidence_left = []
    for t in t_list:
        r = load_plugin('kpl_lab/frame_tools.py', region)
        frame_data = json.loads(r.invoke('extract_frame', dict(case=int(n), second=t, region=region)))
        evidence_left.append(frame_data)
    
    with open(evidence_path, 'w') as f:
        json.dump(evidence_left, f)
    
    start_time = time.time()
    apply(size, mode, n, config_left, evidence_path, skills)
    left_time = time.time() - start_time
    left_calls = len(evidence_left)

    # 右臂
    start_time = time.time()
    run_render(size, mode, n, config_right, [])
    right_time = time.time() - start_time
    right_calls = 0

    # 记录结果
    analysis = {
        "left_arm": {"time": left_time, "calls": left_calls, "evidence_path": evidence_path},
        "right_arm": {"time": right_time, "calls": right_calls, "evidence_path": evidence_path}
    }

    with open("analysis.json", "w") as f:
        json.dump(analysis, f)

if __name__ == "__main__":
    main()
