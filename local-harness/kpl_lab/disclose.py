from pathlib import Path
import os

lab = Path(__file__).resolve().parent

def publish():
    # 目标文件路径
    target_path = lab.parents[1] / '进化agent构建成绩' / '实验进度.tsv'
    target_dir = target_path.parent
    if not target_dir.exists():
        target_dir.mkdir(parents=True)

    # 初始化写入内容
    rows = ['kind\trun_id\tpath\tbytes']
    written = False

    # 处理 raw.txt 文件，匹配 log.json
    for raw_path in (lab / 'runs' / 'initial').rglob('raw.txt'):
        log_path = raw_path.parent / 'log.json'
        if log_path.exists():
            # 读取实际数据（假设从 log.json 中获取 actual 值，但这里不虚构）
            # 实际使用时需根据 log.json 内容填充
            actual = "N/A"  # 保持真实，不虚构
            # 获取 run_id（相对于 lab 的路径）
            run_id = str(raw_path.parent.relative_to(lab))
            # 获取 path（相对于 lab.parents[1] 的路径）
            path = str(raw_path.parent.relative_to(lab.parents[1]))
            # 获取字节大小
            bytes_ = raw_path.stat().st_size
            # 添加行
            rows.append(f"actual\t{run_id}\t{path}\t{bytes_}")

    # 处理 movie.mp4 文件，非空影片
    for movie_path in (lab / 'runs').rglob('movie.mp4'):
        # 检查是否非空（实际需检查文件内容，但这里简单模拟）
        if movie_path.stat().st_size > 0:
            # 获取 run_id（相对于 lab 的路径）
            run_id = str(movie_path.parent.relative_to(lab))
            # 获取 path（相对于 lab.parents[1] 的路径）
            path = str(movie_path.parent.relative_to(lab.parents[1]))
            # 获取字节大小
            bytes_ = movie_path.stat().st_size
            # 添加行
            rows.append(f"screen\t{run_id}\t{path}\t{bytes_}")

    # 写入目标文件
    with open(target_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(rows))
    return str(target_path)

# 注册工具
def register(r):
    r.add_tool('publish_status','登记已存在的试片和原答',{'type':'object'},publish)
