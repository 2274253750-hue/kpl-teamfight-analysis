import os
import subprocess
import shutil
from pathlib import Path
import json

def contact_qa(size, mode, NN, config):
    base = Path(__file__).parent/'runs'/config/size/mode/NN
    base.mkdir(parents=True, exist_ok=True)
    movie = base / 'movie.mp4'
    qa = base / 'qa'
    qa.mkdir(exist_ok=True)

    # 读取冻结卡时间
    w = Path(__file__).resolve().parents[2]
    phase = json.load(open(w / '_work/grading/cards.json'))[NN]['phase']
    cases = json.load(open(w / '_work/cases/NN.json'))

    # 转换为输出秒数
    seconds = []
    for start, end, speed in cases:
        for t in phase:
            t_out = (t - start) * speed
            if t_out >= 0:
                seconds.append(t_out)

    # 添加转折前0.2秒、后0.2秒、结尾定格1秒
    for t in phase:
        seconds.append(t - 0.2)
        seconds.append(t + 0.2)
    seconds.append(phase[-1] + 1.0)

    # 去重并排序
    seconds = sorted(set(seconds))

    # 调用插件
    import sys
    sys.path.append(str(Path(__file__).parent))
    from plugins import Registry
    Registry.invoke('inspect_movie', {'path':str(movie), 'log_dir':str(qa), 'seconds':seconds})
