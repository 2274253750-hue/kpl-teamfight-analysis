import os
import sys
import json
import pathlib
import subprocess
import logging

from qwen_experiment import qa_single, resume_sheets
from qwen_experiment.qa_single import qa_movie
from qwen_experiment.resume_sheets import sheets

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    if len(sys.argv) != 2:
        print("Usage: python -X utf8 script.py <root_directory>", file=sys.stderr)
        sys.exit(1)

    root_dir = pathlib.Path(sys.argv[1])
    if not root_dir.exists():
        print(f"Size directory not found: {root_dir}", file=sys.stderr)
        sys.exit(1)

    # 读取 ../_work/grading/cards.json
    cards_path = root_dir.parent / '_work/grading/cards.json'
    if not cards_path.exists():
        logger.warning(f"cards.json not found at {cards_path}")
    else:
        with open(cards_path, 'r', encoding='utf-8') as f:
            cards = json.load(f)
    else:
        cards = {}

    # 获取所有符合条件的成片
    movie_dirs = []
    for item in root_dir.rglob("*"):
        if item.is_dir() and item.name in ['4', '8']:
            for mode_dir in item.iterdir():
                if mode_dir.is_dir() and mode_dir.name in ['guided', 'auto']:
                    for subitem in mode_dir.iterdir():
                        if subitem.is_file() and subitem.suffix.lower() == '.mp4':
                            movie_dirs.append(subitem)

    # 按照 size/mode 字段名分组
    grouped_movies = {}
    for movie in movie_dirs:
        size = movie.parent.name
        mode = movie.parent.parent.name
        key = (size, mode)
        if key not in grouped_movies:
            grouped_movies[key] = []
        grouped_movies[key].append(movie)

    # 处理每个组
    for (size, mode), movies in grouped_movies.items():
        logger.info(f"Processing group: size={size}, mode={mode}, count={len(movies)}")

        # 调用 qa_movie 进行质检
        for movie in movies:
            try:
                qa_result = qa_movie(movie)
                # 保留原始 qa.json，不覆盖
                qa_json_path = movie.parent.parent / "qa.json"
                if qa_json_path.exists():
                    logger.info(f"qa.json already exists for {movie}, skipping write")
                else:
                    # 写入 qa.json（如果不存在）
                    with open(qa_json_path, 'w', encoding='utf-8') as f:
                        json.dump(qa_result, f, ensure_ascii=False, indent=2)
                    logger.info(f"qa.json written for {movie}")

            except Exception as e:
                logger.error(f"QA failed for {movie}: {e}")
                print(f"QA failed for {movie}: {e}", file=sys.stderr)
                continue  # 继续下一个，不中断整个流程

        # 调用 sheets 生成审核图
        try:
            sheets(movies[0].parent.parent, [m.name for m in movies])
            logger.info(f"Review sheets generated for {movies[0].parent.parent}")
        except Exception as e:
            logger.error(f"Failed to generate review sheets for {movies[0].parent.parent}: {e}")
            print(f"Failed to generate review sheets for {movies[0].parent.parent}: {e}", file=sys.stderr)

if __name__ == "__main__":
    main()
