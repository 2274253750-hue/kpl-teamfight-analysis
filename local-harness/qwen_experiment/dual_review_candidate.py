import os
import subprocess
import json

def double_blind_rating(n, label, picture, out):
    out_dir_4 = os.path.join(out, "4")
    out_dir_8 = os.path.join(out, "8")
    os.makedirs(out_dir_4, exist_ok=True)
    os.makedirs(out_dir_8, exist_ok=True)

    if not os.path.exists(picture):
        raise FileNotFoundError(f"图片路径不存在: {picture}")

    # 保留原始log和judgement，不重跑
    log_4_path = os.path.join(out_dir_4, "log.json")
    log_8_path = os.path.join(out_dir_8, "log.json")
    judgement_4_path = os.path.join(out_dir_4, "judgement.json")
    judgement_8_path = os.path.join(out_dir_8, "judgement.json")

    # 若已存在log或judgement，不覆盖、不重跑
    def check_and_skip(cmd, log_path, judgement_path):
        if os.path.exists(log_path) or os.path.exists(judgement_path):
            print(f"跳过已存在的裁判 {cmd[1]} 输出，不重跑。")
            return True
        return False

    def run_cmd(cmd, log_path, judgement_path):
        try:
            result = subprocess.run(cmd, check=True, capture_output=True, text=True)
            # 保存真实输出和错误
            with open(log_path, 'w', encoding='utf-8') as f:
                f.write(result.stdout)
            if result.stderr:
                with open(os.path.join(os.path.dirname(log_path), "stderr"), 'w', encoding='utf-8') as f:
                    f.write(result.stderr)
            # 保留原始judgement，不覆盖
            if os.path.exists(judgement_path):
                with open(judgement_path, 'r', encoding='utf-8') as f:
                    try:
                        data = json.load(f)
                        # 确保真实错误保留，不覆盖
                        with open(os.path.join(os.path.dirname(judgement_path), "judgement_backup.json"), 'w', encoding='utf-8') as f_backup:
                            json.dump(data, f_backup, ensure_ascii=False, indent=2)
                    except Exception as e:
                        print(f"读取原始judgement失败: {e}")
        except subprocess.CalledProcessError as e:
            print(f"裁判 {cmd[1]} 命令执行失败：{e}")
            # 保留失败记录和真实错误
            with open(log_path, 'w', encoding='utf-8') as f:
                f.write("失败记录：\n" + e.stderr if e.stderr else "")
            raise

    # 裁判4：若失败，不影响裁判8
    cmd_4 = [
        "python", "-X", "utf8", "-m", "kpl_lab.blind",
        "4", n, label, out_dir_4, picture
    ]
    if check_and_skip(cmd_4, log_4_path, judgement_4_path):
        pass  # 跳过
    else:
        run_cmd(cmd_4, log_4_path, judgement_4_path)

    # 裁判8：即使裁判4失败，仍执行
    cmd_8 = [
        "python", "-X", "utf8", "-m", "kpl_lab.blind",
        "8", n, label, out_dir_8, picture
    ]
    if check_and_skip(cmd_8, log_8_path, judgement_8_path):
        pass  # 跳过
    else:
        run_cmd(cmd_8, log_8_path, judgement_8_path)

    print(f"双盲评审完成。裁判4结果存于: {out_dir_4}")
    print(f"裁判8结果存于: {out_dir_8}")
