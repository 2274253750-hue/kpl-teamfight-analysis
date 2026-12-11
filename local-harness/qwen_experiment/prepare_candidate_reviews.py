from kpl_lab.list_pairs import list_pairs
import os
import json
from pathlib import Path
from kpl_lab.material import load_case
from kpl_lab.targets import wanted
from kpl_lab.locate import locate
from qwen_experiment.score_frames import paths_for
from qwen_experiment.score_pixels import review_pixels
from qwen_experiment.film_item import generate_anonymous_review_image  # ✅ 你已确认可用

# 定义输出清单路径（全局）
OUTPUT_LIST_FILE = "review_images_list.txt"

# 生成评审图像的函数（封装原始调用）
def make_review_image(movie_path, film_id, rating_item):
    try:
        result = generate_anonymous_review_image(movie_path, film_id, rating_item)
        if result and os.path.exists(result):
            # 计算文件 hash（简单使用 os.path.getsize，或你可用 hashlib.sha256）
            size = os.path.getsize(result)
            return result, size
        else:
            print(f"⚠️ 生成失败或路径无效：{rating_item} {movie_path}")
            return None, None
    except Exception as e:
        print(f"❌ 错误在生成 {rating_item}：{e}")
        return None, None

# 主批处理函数
def batch_generate_review_images(baseline_dir, summary_dir, output_list_file=OUTPUT_LIST_FILE):
    """
    为每对 baseline & summary 对，生成 V1~V7 的评审图像。
    跳过无机会的 V2。
    输出：路径 + hash 到 output_list_file。
    """
    with open(output_list_file, "w", encoding="utf-8") as f:
        f.write("路径\t大小（字节）\n")  # 头部

    # 遍历你定义的 pair 生成器
    pairs = list_pairs("baseline", summary_dir, baseline_dir)  # 这里你定义的列表生成器

    # 打印进度
    print("开始生成评审图像...")

    for size, mode, n, pathA, pathB in pairs:
        # 获取影片 ID（从路径推断，假设结构为 {movie_id}）
        # 从 pathA 中提取 film_id（如：01, 02...）
        film_id_A = Path(pathA.parent).name  # 假设电影ID是父目录名
        film_id_B = Path(pathB.parent).name  # 同理

        # 确保是 baseline vs summary 对，且有 log.json
        logA = pathA.with_name("log.json")
        logB = pathB.with_name("log.json")

        # 仅对有效对操作
        if not (logA.exists() and logB.exists() and
                pathA.exists() and pathB.exists() and
                pathA.stat().st_size > 0 and pathB.stat().st_size > 0):
            continue

        # 每个 V1~V7 生成图像
        for v in range(1, 8):  # V1 to V7
            v_str = f"V{v}"
            # 获取电影路径（原始路径）
            movie_path_A = str(pathA.parent)  # 一层向上到 movie 目录
            movie_path_B = str(pathB.parent)  # 同理

            # 分别对 A 和 B 生成图像（按你的需求）
            # 注意：你可能需要为 A 和 B 各自生成，或合并生成？根据你的描述是每组每部生成
            # 假设你每组是 A+B 对应的影片，每部生成 V1~V7 图片，按你的例子是为每个 movie 的 V 项生成

            # 这里我们对 A 和 B 分别生成（按你的示例结构）
            # 但根据你的说明，每组“每一部baseline和summary” → 可能是指每组中的每个 movie_id
            # 但你示例中的 movie 路径是 movie.mp4 所在目录，如：qwen_experiment\runs\baseline\4\guided\01\score_qa\...

            # 我们生成的是：每个 movie_id + V{v} 生成一张图
            # 对于每个 V，我们生成两张图？还是一个合并图？根据你的例子是“评审合图”
            # 按你示例：qwen_experiment\runs\baseline\4\guided\01\score_qa\01\V4\sheet\combined.jpg
            # 说明：每个 movie_id 对应一个 V 图，由 generate_anonymous_review_image 生成。

            # 所以：对每个 movie_id，生成 V1~V7 图片

            # 生成 A 的图像
            try:
                path = f'{movie_path_A}/score_qa/{film_id_A}/{v_str}/sheet/combined.jpg'
                with open(path, 'rb') as f:
                    result_A = path
                    size_A = os.path.getsize(path)
            except FileNotFoundError:
                raise FileNotFoundError(f'图像文件未找到: {path}')
            result_B, size_B = make_review_image(movie_path_B, film_id_B, v_str)

            # 检查是否生成成功
            if result_A:
                with open(output_list_file, "a", encoding="utf-8") as f:
                    f.write(f"{result_A}\t{size_A}\n")
                print(f"✅ 生成：{result_A} (size: {size_A})")
            else:
                print(f"⚠️ A 生成失败：{film_id_A} V{v}")

            if result_B:
                with open(output_list_file, "a", encoding="utf-8") as f:
                    f.write(f"{result_B}\t{size_B}\n")
                print(f"✅ 生成：{result_B} (size: {size_B})")
            else:
                print(f"⚠️ B 生成失败：{film_id_B} V{v}")

    print(f"✅ 完成。评审图像清单已保存至：{output_list_file}")

# 示例调用（你可以在脚本末尾直接运行）
if __name__ == "__main__":
    # 假设你的 lab 路径是根目录
    lab_root = Path("qwen_experiment")  # 请根据实际路径修改
    batch_generate_review_images("baseline", "summary", "review_images_list.txt")
