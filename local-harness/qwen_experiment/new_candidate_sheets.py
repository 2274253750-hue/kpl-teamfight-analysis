import os
import json
import subprocess
import sys
from pathlib import Path
from typing import List, Set, Optional

def get_film_opportunities(card_path: str) -> List[str]:
    """从评分卡中读取该片的film_opportunities"""
    with open(card_path, 'r', encoding='utf-8') as f:
        cards = json.load(f)
    return cards.get('film_opportunities', [])

def read_frame_paths(movie_path: str, film_id: str, rating_item: str) -> List[str]:
    """读取抽帧路径"""
    qa_dir = Path(movie_path) / 'score_qa'
    frame_paths = []
    for p in qa_dir.glob(f"{film_id}/{rating_item}/*.png"):
        frame_paths.append(str(p))
    return frame_paths

def generate_review_image(movie_path: str, film_id: str, rating_item: str, out_dir: str) -> bool:
    """生成评审图"""
    try:
        if not os.path.exists(out_dir):
            os.makedirs(out_dir, exist_ok=True)
        
        # 调用现有的生成函数
        from qwen_experiment.score_frames import paths_for
        from qwen_experiment.score_pixels import review_pixels
        frame_paths = paths_for(film_id, out_dir, rating_item)
        result = review_pixels(frame_paths, rating_item, out_dir)
        return result
    except Exception as e:
        print(f"Error generating review image for {film_id} {rating_item}: {e}", file=sys.stderr)
        return False

def main():
    if len(sys.argv) < 2:
        print("Usage: python generate_review_images.py <candidate1> [candidate2 ...]", file=sys.stderr)
        sys.exit(1)
    
    candidates = sys.argv[1:]
    card_path = "../_work/grading/cards.json"
    
    # 读取评分卡
    try:
        film_opportunities = get_film_opportunities(card_path)
    except Exception as e:
        print(f"Error loading card: {e}", file=sys.stderr)
        sys.exit(1)
    
    processed = set()
    for candidate in candidates:
        movie_path = Path(candidate)
        if not movie_path.exists() or not movie_path.is_dir():
            print(f"Warning: {candidate} is not a valid directory", file=sys.stderr)
            continue
        
        # 遍历所有已有的movie.mp4
        movie_file = movie_path / "movie.mp4"
        if not movie_file.exists():
            print(f"Warning: {movie_file} does not exist, skipping", file=sys.stderr)
            continue
        
        # 读取film_opportunities
        film_id = movie_path.name
        opportunities = [op for op in film_opportunities if op['film_id'] == film_id]
        if not opportunities:
            print(f"Warning: No film opportunities found for {film_id}, skipping", file=sys.stderr)
            continue
        
        # 为每个opportunity生成评审图
        for op in opportunities:
            rating_item = op['rating_item']
            out_dir = movie_path / "score_qa" / film_id / rating_item
            if out_dir.exists():
                # 检查是否已存在评审图
                if os.path.exists(out_dir / "review.png"):
                    print(f"{movie_path}/{rating_item}\t{out_dir / 'review.png'}\t{out_dir / 'review.png'.stat().st_size}")
                    continue
            if not os.path.exists(out_dir):
                os.makedirs(out_dir, exist_ok=True)
            
            # 生成评审图
            success = generate_review_image(str(movie_path), film_id, rating_item, str(out_dir))
            if success:
                print(f"{movie_path}/{rating_item}\t{out_dir / 'review.png'}\t{out_dir / 'review.png'.stat().st_size}")
            else:
                print(f"Failed to generate review image for {movie_path}/{rating_item}", file=sys.stderr)

if __name__ == "__main__":
    main()
