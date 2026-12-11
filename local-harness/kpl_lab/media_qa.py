import subprocess
import json
import hashlib
from pathlib import Path
from typing import List

def inspect_movie(path: str, log_dir: str, seconds: List[float]) -> List[str]:
    w = Path(__file__).resolve().parents[2]
    ff = exe = next((w / '_work/btools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe'))
    log_path = Path(log_dir) / 'qa.json'
    log_data = []

    # 完整解码
    subprocess.run([
        ff, '-nostdin', '-v', 'error', '-xerror', '-i', path, '-map', '0:v:0', '-map', '0:a:0', '-f', 'null', '-'
    ], check=True)

    # 逐秒抽帧
    output_images = []
    for sec in seconds:
        img_path = log_path.parent / f'frame_{sec:.3f}.jpg'
        cmd = [
            ff, '-nostdin', '-v', 'error', '-xerror', '-ss', str(sec), '-i', path,
            '-frames:v', '1', '-f', 'image2', '-y', str(img_path)
        ]
        subprocess.run(cmd, check=True)

        # 计算 SHA256
        with open(img_path, 'rb') as f:
            sha256 = hashlib.sha256(f.read()).hexdigest()
        # 获取尺寸（仅作示例，实际需用 ffprobe 或 opencv）
        # 这里简化处理，真实场景需额外工具获取尺寸
        width, height = __import__('PIL.Image', fromlist=['open']).open(img_path).size  # 替换为实际尺寸获取逻辑
        log_data.append({
            'sha256': sha256,
            'width': width,
            'height': height,
            'timestamp': sec
        })

        output_images.append(str(img_path))

    # 保存日志
    with open(log_path, 'w', encoding='utf-8') as f:
        json.dump(log_data, f, ensure_ascii=False, indent=2)

    return output_images
