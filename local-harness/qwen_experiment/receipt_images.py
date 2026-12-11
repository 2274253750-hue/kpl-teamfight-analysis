from pathlib import Path
import hashlib
import glob

def receipt_images(text, n):
    cache = Path('kpl_lab/cache/frames')
    # 将 glob 返回的字符串列表转为 Path 对象列表
    patterns = [Path(p) for p in glob.glob(f'{cache}/{n}_*_top_quarter.jpg')]
    hashes = [hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(patterns)]
    matched = [p for p in patterns if hashlib.sha256(p.read_bytes()).hexdigest() in text.lower()]
    if len(matched) != 3:
        raise ValueError("Exactly three matches required")
    return [str(p) for p in matched]


# 为测试脚本保留原结构，可直接运行
if __name__ == "__main__":
    try:
        result = receipt_images(Path('experiment_bootstrap/984.response.txt').read_text(encoding='utf-8-sig'), '07')
        print(result)
    except Exception as e:
        print(f"Error: {e}")
