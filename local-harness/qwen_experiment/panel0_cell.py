def run_cell(size, mode, n):
    import qwen_experiment.build_panel_one as bp
    import os
    import json
    import traceback

    # 基础路径定义
    source_jpg = f"qwen_experiment/runs/baseline/{size}/{mode}/{n}/score_qa/frame_0.000.jpg"
    old_log = f"qwen_experiment/runs/watch_config/{size}/{mode}/{n}/log.json"

    # 定义四个开关的 kind 和 directory
    kinds = ["caption", "chart", "map", "close"]  # 顺序：关闭臂 + 三个开启臂
    directories = [
        f"qwen_experiment/panel0_inputs/{size}/{mode}/{n}/caption",
        f"qwen_experiment/panel0_inputs/{size}/{mode}/{n}/chart",
        f"qwen_experiment/panel0_inputs/{size}/{mode}/{n}/map",
        f"qwen_experiment/panel0_inputs/{size}/{mode}/{n}/close"
    ]

    # 检查源文件是否存在
    if not os.path.exists(source_jpg):
        print(f"[INFO] Source image not found: {source_jpg}")
        return

    # 检查旧稿文件是否存在
    if not os.path.exists(old_log):
        print(f"[INFO] Old log not found: {old_log}")
        return

    # 为每个开关调用 build_one
    for i, kind in enumerate(kinds):
        directory = directories[i]
        # 创建目录
        os.makedirs(os.path.dirname(directory), exist_ok=True)
        try:
            # 构建参数
            enabled = kind != 'close'
            # 调用真实函数
            bp.build_one(size, mode, n, region='caption' if kind == 'close' else kind, enabled=enabled, kind='panel0_'+kind, directory=directory, old_log=old_log, source_jpg=source_jpg)
            print(f"[SUCCESS] {kind} panel built successfully.")
        except Exception as e:
            traceback.print_exc()
            print(f"[FAILED] {kind} panel build failed, continue to next.")

    print(f"[INFO] All panels for {size}/{mode}/{n} processed.")
