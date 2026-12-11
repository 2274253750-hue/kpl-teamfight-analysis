import os
from pathlib import Path
from qwen_experiment.baseline_v1 import run_draft, run_render, run_ask_images
from qwen_experiment.story import analyze
from kpl_lab.render_movie import render_movie
from kpl_lab.media_qa import inspect_movie

def register(registry):
    registry.add_tool('draft', 'Generate a draft plan', {'type': 'object'}, analyze)
    registry.add_tool('render', 'Render a movie from a plan', {'type': 'object'}, render_movie)
    registry.add_tool('inspect_movie', 'Inspect a movie for quality', {'type': 'object'}, inspect_movie)

# 第一批次：6个开发片 01–03、07–09 × 4B/8B × guided/auto
# 优先跑：01,03,07,09 → 4B & 8B × guided & auto → 4组 × 2种 → 8组
# 分组：按 size + mode + n 组合存储产物

def run_first_batch():
    config_base = "qwen3-vl:8b-instruct-q4_K_M"
    base_path = "qwen_experiment/runs"
    skill_paths = [
        "examples/skills/summary/SKILL.md",
        "kpl_lab/skills/economy/SKILL.md",
        "kpl_lab/skills/map/SKILL.md",
        "kpl_lab/skills/select/SKILL.md",
        "kpl_lab/skills/turn/SKILL.md"
    ]
    sizes = ["4", "8"]  # 实际 size 参数值
    modes = ["guided", "auto"]
    n_vals = ["01", "03", "07", "09"]  # 片号字符串，直接用于文件名
    films = ["01", "03", "07", "09"]
    
    for film in films:
        for size in sizes:
            for mode in modes:
                for n in n_vals:
                    if n != film:  # 避免重复，只对目标片号执行
                        continue
                    sub_dir = f"{base_path}/{config_base}/{size}/{mode}/{n}"
                    os.makedirs(sub_dir, exist_ok=True)
                    # 跳过已存在产物，避免覆盖失败（用户要求禁止重试覆盖）
                    if (os.path.exists(os.path.join(sub_dir, "analysis.json")) or 
                        os.path.exists(os.path.join(sub_dir, "movie.mp4"))):
                        print(f"Skip {film} {size} {mode} {n} (already exists or failed)")
                        continue
                    
                    # 优先运行 draft
                    draft_result = run_draft(size, mode, n, config_base, skill_paths)
                    if draft_result is None:
                        print(f"Draft failed for {film} {size} {mode} {n}")
                        continue
                    
                    render_result = run_render(size, mode, n, config_base, skill_paths)
                    if render_result is None:
                        print(f"Render failed for {film} {size} {mode} {n}")
                        continue

run_first_batch()
