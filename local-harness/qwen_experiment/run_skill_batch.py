import os
import shutil
from qwen_experiment.baseline_v1 import run_draft, run_render

def run_skill_batch(config_name, *skill_paths):
    """
    通用单skill筛选批次：遍历24格（4组×6段），使用同一初始原答、同一制作函数和渲染函数。
    输出独立保存到 qwen_experiment/runs/<配置名>/，跳过已有正常片，analysis缺片仍需render。
    """
    # 定义24格的参数组合
    sizes = ['4', '8']
    modes = ['guided', 'auto']
    n_list = ['01', '02', '03', '07', '08', '09']
    combinations = [(size, mode, n) for size in sizes for mode in modes for n in n_list]
    
    # 创建输出根目录
    output_root = f"qwen_experiment/runs/{config_name}"
    if not os.path.exists(output_root):
        os.makedirs(output_root)
    
    # 遍历每组参数
    for size, mode, n in combinations:
        path = f"{output_root}/{size}/{mode}/{n}"
        
        # 创建目录
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        # 检查是否已存在movie.mp4
        movie_exists = os.path.exists(os.path.join(path, "movie.mp4"))
        analysis_exists = os.path.exists(os.path.join(path, "analysis.json"))
        
        if movie_exists:
            print(f"跳过已存在的正常片: {path}")
            continue
            
        # 如果analysis缺失，先运行draft，否则只运行render
        if not analysis_exists:
            print(f"运行draft: {path}")
            run_draft(size, mode, n, config_name, list(skill_paths))
            # 生成analysis后自动触发render
            run_render(size, mode, n, config_name, list(skill_paths))
        else:
            print(f"仅运行render: {path}")
            run_render(size, mode, n, config_name, list(skill_paths))

# =============================
# 调用示例（终端命令）
# =============================
# python your_script.py summary examples/skills/summary
# python your_script.py economy kpl_lab/skills/economy
# python your_script.py map kpl_lab/skills/map
# python your_script.py select kpl_lab/skills/select
# python your_script.py turn kpl_lab/skills/turn
# =============================

# 为方便直接调用，可保存为单文件并使用上述命令

if __name__ == "__main__":
    import sys
    import argparse
    

    parser = argparse.ArgumentParser(description="Run skill batch with given config and skill paths.")
    parser.add_argument("config_name", help="Name of the config to use")
    parser.add_argument("skill_paths", nargs="*", help="Paths to skill files")

    args = parser.parse_args()

    try:
        run_skill_batch(args.config_name, *args.skill_paths)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
