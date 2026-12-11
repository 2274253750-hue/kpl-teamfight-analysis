import sys
import os
from pathlib import Path
import json
from qwen_experiment.raw_score import raw_score

def main():
    base_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    scores = []
    for mp4 in base_dir.glob("*/*/*/movie.mp4"):
        size, mode, n, _ = mp4.relative_to(base_dir).parts
        score_dir = mp4.parent / "score_qa" / n
        if not score_dir.exists():
            continue
        # 读取 ../_work/grading/cards.json 中当前 n 的 film_opportunities
        cards_path = Path("../_work/grading/cards.json")
        with open(cards_path, 'r', encoding='utf-8') as f:
            cards = json.load(f)
        ops = {k: cards[n]['film_opportunities'][k] for k in cards[n]['film_opportunities'].keys()}
        score = raw_score(str(score_dir), ops)
        # 构造输出结构
        scores.append({
            "config": base_dir.name,
            "size": size,
            "mode": mode,
            "n": n,
            "score": score
        })
    # 输出到标准输出
    for s in scores:
        print(json.dumps(s, ensure_ascii=False))

if __name__ == "__main__":
    main()
