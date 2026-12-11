from pathlib import Path
from qwen_experiment.movie_hash_pairs import sha256_file

def main():
    base_path = Path('qwen_experiment/runs')
    results = []
    
    # 遍历所有 movie.mp4 文件，只处理非空真实成片
    for run_dir in base_path.rglob('movie.mp4'):
        # 跳过空目录或非真实成片（根据上下文，假设非空即真实）
        if not run_dir.exists() or run_dir.stat().st_size == 0:
            continue
            
        # 获取相对路径（相对于 base_path）
        rel_path = run_dir.relative_to(base_path)
        # 计算 SHA256 哈希
        hash_val = sha256_file(run_dir)
        
        # 仅记录非空且有效的文件
        if hash_val:
            results.append(f"{rel_path}\t{hash_val}")
    
    # 按遍历顺序输出，带表头
    print("relative_path\tsha256")
    for line in results:
        print(line)

if __name__ == "__main__":
    main()
