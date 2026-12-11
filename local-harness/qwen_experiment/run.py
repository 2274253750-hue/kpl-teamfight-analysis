#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
from qwen_experiment.dev_cells import cells
from qwen_experiment.frame_pair import pair

def main():
    # 生成所有组合
    for s, m, n, r in cells():
        print(f"Processing: size={s}, mode={m}, n={n}, region={r}")
        pair(s, m, n, r)

if __name__ == "__main__":
    main()
