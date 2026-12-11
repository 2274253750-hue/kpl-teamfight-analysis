# qwen_experiment/formal_film_check.py
import os
import json
from pathlib import Path
from typing import List, Optional

def formal_film_check(movie: Path) -> List[Path]:
    """
    为一部已存在的正式开发成片生成匿名送审图。
    仅限 qwen_experiment/runs 下的影片 (片号 01-09)。
    跳过已有送审图，只生成新图。
    """
    base_dir = movie.parent
    # 读取卡片定义
    cards_json = Path("../_work/grading/cards.json")
    if not cards_json.exists():
        return []
    with cards_json.open("r", encoding="utf-8") as f:
        cards_data = json.load(f)
    film_opportunities = []
    for card in cards_data:
        if "film_opportunities" in card:
            film_opportunities.extend(card["film_opportunities"])

    # 避免重复
    existing_check_files = set()
    for check_dir in base_dir.glob("check_*"):
        if check_dir.is_dir() and check_dir.name.startswith("check_"):
            existing_check_files.add(check_dir.name)
    
    # 生成新送审图
    check_files = []
    for opportunity in film_opportunities:
        for check_dir in ["check_01", "check_02", "check_03", "check_07", "check_08", "check_09"]:
            if check_dir not in existing_check_files:
                new_check_dir = base_dir / check_dir
                if not new_check_dir.exists():
                    new_check_dir.mkdir(parents=True, exist_ok=True)
                # 生成送审图文件名（匿名化）
                check_files.append(new_check_dir / f"review_{opportunity.replace(' ', '_')}.jpg")
            else:
                # 有送审图则跳过
                pass
    return check_files

def register(registry):
    registry.register("formal_film_check", formal_film_check)
