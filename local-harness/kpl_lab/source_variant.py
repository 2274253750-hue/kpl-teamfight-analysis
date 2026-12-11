from pathlib import Path
import json
import hashlib
import sys
from local_harness import Registry, load_plugin

def apply(size, mode, n, config, evidence, skills):
    base = Path(__file__).parent / 'runs' / config / size / mode / n
    base.mkdir(parents=True, exist_ok=True)
    
    # 读取证据文件
    evidence_path = Path(evidence)
    with open(evidence_path, 'r') as f:
        evidence_data = json.load(f)
    
    # 收集 paths 并校验 sha256
    paths = []
    for item in evidence_data:
        path = item['path']
        sha256 = item['sha256']
        full_path = Path(path)
        if not full_path.exists():
            raise FileNotFoundError(f"File not found: {full_path}")
        
        with open(full_path, 'rb') as f:
            file_bytes = f.read()
            if hashlib.sha256(file_bytes).hexdigest() != sha256:
                raise AssertionError(f"SHA256 mismatch for {full_path}: expected {sha256}, got {hashlib.sha256(file_bytes).hexdigest()}")
        
        paths.append(str(full_path))
    
    # 复制 evidence.json 到 base 目录
    destination = base / 'evidence.json'
    destination.parent.mkdir(parents=True, exist_ok=True)
    with open(destination, 'w') as f:
        json.dump(evidence_data, f, indent=2)
    
    # 初始化 Registry 并调用 draft
    r = Registry()
    load_plugin('kpl_lab/plugins.py', r)
    r.invoke('draft', dict(
        n=n,
        mode=mode,
        model=f'qwen3-vl:{size}b-instruct-q4_K_M',
        skills=skills,
        images=paths,
        log_dir=str(base),
        revision=None
    ))

if __name__ == '__main__':
    if len(sys.argv) < 6:
        raise ValueError("Expected at least 6 arguments: size, mode, n, config, evidence, skills")
    # 保留原始 sys.argv[6:] 作为 skills
    skills = sys.argv[6:]
    apply(*sys.argv[1:6], skills)
