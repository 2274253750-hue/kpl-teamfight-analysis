import sys
from pathlib import Path
import subprocess

def times(n):
    # 假设 times(n) 是一个返回时间点列表的函数，这里保持原样不修改
    # 注意：在实际代码中，times 应该是 kpl_lab.case_times 中定义的函数
    return [i * 0.5 for i in range(1, n+1)]  # 示例，实际应依赖真实实现

if __name__ == "__main__":
    size, mode, n, config = sys.argv[1:5]
    base = Path(__file__).parent / 'runs' / config / size / mode / n
    from kpl_lab.case_times import times

    subprocess.run([
        sys.executable,
        '-X', 'utf8',
        '-m', 'kpl_lab.qa_one',
        str(base / 'movie.mp4'),
        str(base / 'watch'),
        *map(str, times(n))
    ], check=True)
