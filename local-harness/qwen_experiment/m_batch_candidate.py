import os
from kpl_lab.list_pairs import list_pairs
from qwen_experiment import check_m

def batch_score():
    base_dir = "qwen_experiment/original_grades"
    os.makedirs(base_dir, exist_ok=True)
    pairs = list_pairs('baseline', 'summary', 'qwen_experiment')
    for size, mode, n, pathA, pathB in pairs:
        if not pathA or not pathB:
            continue
        label = "M1"  # 示例，可扩展为 M1-M7
        for judge in ['4', '8']:
            dest = os.path.join(base_dir, size, mode, n, label, judge)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            try:
                check_m(size, mode, n, label, judge, dest)
            except Exception as e:
                print(f"Error at {size}/{mode}/{n}/{label}/{judge}: {e}")
                # 可选：记录错误或跳过，不重写已有文件

# 仅需运行一次即可枚举24格并批量评分
if __name__ == "__main__":
    batch_score()
