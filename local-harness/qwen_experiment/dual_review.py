import os
import subprocess

def double_blind_rating(n, label, picture, out):
    """
    为电影片号n、评分项label、图片picture，调用kpl_lab.blind模块对裁判4和8分别进行双盲评审。
    图片路径必须已存在，输出目录结构按裁判编号分目录。
    不选图、不预判分数。
    """
    # 构建裁判4的输出目录和命令
    out_dir_4 = os.path.join(out, "4")
    os.makedirs(out_dir_4, exist_ok=True)

    # 构建裁判8的输出目录和命令
    out_dir_8 = os.path.join(out, "8")
    os.makedirs(out_dir_8, exist_ok=True)

    # 确认图片路径存在
    if not os.path.exists(picture):
        raise FileNotFoundError(f"图片路径不存在: {picture}")

    # 构建裁判4的命令
    cmd_4 = [
        "python", "-X", "utf8", "-m", "kpl_lab.blind",
        "4", n, label, out_dir_4, picture
    ]

    # 构建裁判8的命令
    cmd_8 = [
        "python", "-X", "utf8", "-m", "kpl_lab.blind",
        "8", n, label, out_dir_8, picture
    ]

    # 执行裁判4的命令
    try:
        result_4 = subprocess.run(cmd_4, check=True, capture_output=True, text=True)
        print("裁判4命令执行成功，输出：")
        print(result_4.stdout)
    except subprocess.CalledProcessError as e:
        print("裁判4命令执行失败：")
        print(e.stderr)

    # 执行裁判8的命令
    try:
        result_8 = subprocess.run(cmd_8, check=True, capture_output=True, text=True)
        print("裁判8命令执行成功，输出：")
        print(result_8.stdout)
    except subprocess.CalledProcessError as e:
        print("裁判8命令执行失败：")
        print(e.stderr)
        raise

    print(f"双盲评审完成。裁判4结果存于: {out_dir_4}")
    print(f"裁判8结果存于: {out_dir_8}")

# 示例调用函数（以V4为例）
if __name__ == "__main__":
    # 图片路径已知：qwen_experiment/runs/baseline/4/guided/01/score_qa/01/V4/sheet/combined.jpg
    picture_path = "qwen_experiment/runs/baseline/4/guided/01/score_qa/01/V4/sheet/combined.jpg"
    # 评分项标签设为 "V4"
    label = "V4"
    # 片号设为 "01"
    n = "01"
    # 输出根目录设为 qwen_experiment/ratings
    out_root = "qwen_experiment/ratings"

    # 调用函数
    double_blind_rating(n, label, picture_path, out_root)
