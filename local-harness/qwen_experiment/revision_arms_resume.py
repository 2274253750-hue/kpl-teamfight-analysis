import os
import json
import logging
from typing import Optional

def text_revision(size, mode, n, watch_images):
    """支持从故障继续的文本返修任务"""
    config = "text_config"
    parentconfig = "baseline"
    log_path = os.path.join(os.path.dirname(__file__), "runs", config, str(size), mode, str(n), "log.json")
    
    # 如果 log.json 存在，立即返回（表示已成功或已中断）
    if os.path.exists(log_path):
        logging.info(f"文本返修任务 {config} 已存在 log.json，跳过执行。")
        return

    try:
        from qwen_experiment.revision_task import run
        from qwen_experiment.baseline_v1 import run_render
        run(size, mode, n, config, parentconfig, watch_images)
        run_render(size, mode, n, config, [])
        # 不再写入 log.json，保留原始模型回执证据
        logging.info(f"文本返修任务 {config} 成功完成。")
    except Exception as e:
        # 记录异常但不抛出，让上层继续
        logging.error(f"文本返修任务 {config} 执行失败，异常: {str(e)}")
        # 不写入 log.json，保留原始日志证据
        pass

def watch_revision(size, mode, n, watch_images):
    """支持从故障继续的观看返修任务"""
    config = "watch_config"
    parentconfig = "baseline"
    log_path = os.path.join(os.path.dirname(__file__), "runs", config, str(size), mode, str(n), "log.json")
    
    # 如果 log.json 存在，立即返回
    if os.path.exists(log_path):
        logging.info(f"观看返修任务 {config} 已存在 log.json，跳过执行。")
        return

    try:
        from qwen_experiment.revision_task import run
        from qwen_experiment.baseline_v1 import run_render
        run(size, mode, n, config, parentconfig, watch_images)
        run_render(size, mode, n, config, [])
        # 不再写入 log.json，保留原始模型回执证据
        logging.info(f"观看返修任务 {config} 成功完成。")
    except Exception as e:
        # 记录异常但不抛出，让上层继续
        logging.error(f"观看返修任务 {config} 执行失败，异常: {str(e)}")
        # 不写入 log.json，保留原始日志证据
        pass
