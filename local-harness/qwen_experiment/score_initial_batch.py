import os
from kpl_lab.list_pairs import list_pairs
from qwen_experiment.check_m import check as check_m

def batch_score():
    base_dir = "qwen_experiment/original_grades"
    os.makedirs(base_dir, exist_ok=True)
    pairs = list_pairs('baseline', 'summary', 'qwen_experiment')
    for size, mode, n, pathA, pathB in pairs:
        if not pathA or not pathB:
            continue
        # 生成 M1 到 M7 的标签
        for label in ['M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'M7']:
            # 枚举 4B 和 8B 的判断模型
            for judge in ['4', '8']:
                dest = os.path.join(base_dir, size, mode, n, label, judge)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                try:
                    # 确保实际评分函数可调用
                    result = check_m(size, mode, n, label, judge, dest)
                    # 可选：记录结果或打印
                    if result is not None:
                        print(f"Success at {size}/{mode}/{n}/{label}/{judge}: {result}")
                except Exception as e:
                    # 保留失败记录，不覆盖原有数据
                    print(f"Error at {size}/{mode}/{n}/{label}/{judge}: {e}")
                    # 不重写已有文件，仅记录错误

# 仅需运行一次即可枚举24格并批量评分
if __name__ == "__main__":
    batch_score()
