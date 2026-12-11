# main.py
import os
from pathlib import Path
from typing import Generator

def list_pairs(a, b, lab):
    lab_path = Path(lab)
    for size in ('4', '8'):
        for mode in ('auto', 'guided'):
            for n in ('01', '02', '03', '07', '08', '09'):
                pathA = lab_path / 'runs' / a / size / mode / n / 'movie.mp4'
                pathB = lab_path / 'runs' / b / size / mode / n / 'movie.mp4'
                logA = pathA.with_name('log.json')
                logB = pathB.with_name('log.json')
                if (logA.exists() and logB.exists() and
                    pathA.exists() and pathB.exists() and
                    pathA.stat().st_size > 0 and pathB.stat().st_size > 0):
                    yield (size, mode, n, pathA, pathB)

def pictures(tsv):
    with open(tsv, 'r', encoding='utf-8') as f:
        header = f.readline().strip()
        for line in f:
            parts = line.strip().split('\t')
            if len(parts) >= 2:
                path = parts[0]
                yield path

def generate_anonymous_review_image(movie_path, film_id, rating_item):
    qa_dir = f"{movie_path}/score_qa"
    frame_paths = paths_for(film_id, qa_dir, rating_item)
    out_dir = f"{movie_path}/score_qa/{film_id}/{rating_item}"
    result = review_pixels(frame_paths, rating_item, out_dir)
    return result

# ======== MAIN PROGRAM ========
if __name__ == '__main__':
    # 请替换以下变量为你实际路径和文件名
    lab_dir = Path("./local-harness")  # 替换为实际的 lab 目录路径
    tsv_file = lab_dir / "candidate_pairs.tsv"  # 替换为实际的 TSV 文件路径
    candidate_id = "candidate_01"  # 替换为你指定的候选 ID

    # 读取 TSV 文件中的所有路径
    all_paths = list(pictures(tsv_file))

    # 根据 candidate_id 找到对应的成片对
    candidate_pairs = []
    for a, b, lab in list_pairs(candidate_id, candidate_id, lab_dir):
        # 仅处理当前候选对（如需扩展，请修改）
        candidate_pairs.append((a, b, lab))

    # 可选：打印匹配结果以调试
    print(f"Found candidate pairs for {candidate_id}:")
    for size, mode, n, pathA, pathB in candidate_pairs:
        print(f"  {size}x{mode}-{n}: {pathA} vs {pathB}")

    # 对每个成片对，生成匿名评分图像
    for size, mode, n, pathA, pathB in candidate_pairs:
        # 指定电影 ID 为 candidate_id，根据需要填写
        film_id = candidate_id
        rating_item = f"{size}_{mode}_{n}"  # 评分项名称，可自定义

        # 生成评分图像
        try:
            result = generate_anonymous_review_image(pathA, film_id, rating_item)
            print(f"✅ Generated image for {film_id} - {rating_item} from {pathA}")
        except Exception as e:
            print(f"❌ Failed for {pathA}: {e}")

    # 输出保存路径（如需要，可打印或写入文件）
    print(f"\n✅ Process complete. Results saved in: {lab_dir / 'score_qa'}")
