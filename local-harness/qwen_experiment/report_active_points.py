import json
from pathlib import Path
from qwen_experiment.active_verify import verify

for n in '01','02','03','07','08','09':
    manifest = Path(f'experiment_bootstrap/999.{n}.manifest.json')
    if not manifest.exists():
        print(f"片号 {n}: 未找到 manifest")
        continue
    data = json.loads(manifest.read_text(encoding='utf-8-sig'))
    for row in data:
        try:
            res = verify(n, row)
            status = "成功" if res != 'null' else "失败"
            print(f"片号 {n}, source_seconds: {row['source_seconds']}, sha256: {row['sha256']}, 状态: {status}, 验证结果: {res}")
        except FileNotFoundError as e:
            print(f"片号 {n}, source_seconds: {row['source_seconds']}, sha256: {row['sha256']}, 异常: {e}")
        except Exception as e:
            print(f"片号 {n}, source_seconds: {row['source_seconds']}, sha256: {row['sha256']}, 异常: {type(e).__name__}: {e}")
