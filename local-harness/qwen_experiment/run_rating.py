#!/usr/bin/env python3
import json
import sys
from pathlib import Path
from local_harness import Registry
from kpl_lab.judge import rate

# 获取当前工作目录
w = Path(__file__).resolve().parents[2]

# 读取评分卡配置
cards = json.loads((w / '_work/grading/cards.json').read_text(encoding='utf-8-sig'))

# 解析命令行参数
n = sys.argv[1]  # 片段编号
model_size = sys.argv[2]  # 模型大小 (4b or 8b)
label = sys.argv[3]  # 评分标签
frames = sys.argv[4:]  # 帧路径列表

# 获取当前片段的评分标准
c = cards[n]['film_opportunities'][label]
if c:
    # 创建工具注册器并添加评分工具
    r = Registry()
    r.add_tool('rate', 'Blind review', {'type': 'object'}, rate)
    
    # 调用评分函数
    result = r.invoke('rate', dict(
        model=f'qwen3-vl:{model_size}b-instruct-q4_K_M',
        criteria=c,
        frames=frames,
        log_dir=sys.argv[5] if len(sys.argv) > 5 else None
    ))
    
    # 输出结果
    print(result)
else:
    print("No criteria found for this label.")
