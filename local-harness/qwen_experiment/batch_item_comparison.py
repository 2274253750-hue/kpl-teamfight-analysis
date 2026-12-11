import os
import subprocess
import glob

root = input("请输入根目录路径: ").strip()
for dirpath, dirnames, filenames in os.walk(root):
    if os.path.exists(os.path.join(dirpath, "4/judgement.json")) and os.path.exists(os.path.join(dirpath, "8/judgement.json")):
        out_tsv = os.path.join(dirpath, "pair.tsv")
        cmd = [
            "python", "-X", "utf8", "-m", "qwen_experiment.item_comparison",
            os.path.join(dirpath, "4/judgement.json"),
            os.path.join(dirpath, "8/judgement.json"),
            out_tsv
        ]
        try:
            subprocess.run(cmd, check=True, capture_output=False, text=True)
        except subprocess.CalledProcessError:
            print(f"跳过目录: {dirpath} (命令执行失败)")
        except FileNotFoundError:
            print(f"跳过目录: {dirpath} (Python 或模块未找到)")
