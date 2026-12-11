import os
import json
import hashlib
from pathlib import Path

# 目标路径
OUTPUT_PATH = "../进化agent构建成绩/正式流程筛选/24对基线与现成skill核验.tsv"

# 获取所有组的目录（假设结构一致）
BASELINE_DIR = "qwen_experiment/runs/baseline"
SUMMARY_DIR = "qwen_experiment/runs/summary"

def get_sha256_from_file(filepath):
    """计算文件的SHA256"""
    try:
        with open(filepath, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except Exception:
        return "N/A"

def extract_log_info(log_path):
    """从log.json中提取 raw.id, image_sha256, elapsed_seconds"""
    try:
        with open(log_path, "r", encoding="utf-8") as f:
            log_data = json.load(f)
            return {
                "raw_id": log_data.get("raw.id", "N/A"),
                "image_sha256": log_data.get("inputs", [{}])[0].get("image_sha256", "N/A"),
                "elapsed_seconds": log_data.get("inputs", [{}])[0].get("elapsed_seconds", "N/A")
            }
    except Exception:
        return {"raw_id": "N/A", "image_sha256": "N/A", "elapsed_seconds": "N/A"}

def extract_qa_info(qa_path):
    """从qa.json中提取抽帧记录（若存在）"""
    try:
        with open(qa_path, "r", encoding="utf-8") as f:
            qa_data = json.load(f)
            return json.dumps(qa_data, ensure_ascii=False, separators=(',', ':'))  # 简化记录
    except Exception:
        return "N/A"

def get_video_sha256(video_path):
    """获取视频文件的SHA256"""
    try:
        return get_sha256_from_file(video_path)
    except Exception:
        return "N/A"

def process_pair(baseline_video, summary_video, baseline_log, summary_log, baseline_qa, summary_qa):
    """处理一对视频及其对应日志，计算SHA256和时间"""
    baseline_sha256 = get_video_sha256(baseline_video)
    summary_sha256 = get_video_sha256(summary_video)

    baseline_time = baseline_log.get("elapsed_seconds", "N/A")
    summary_time = summary_log.get("elapsed_seconds", "N/A")

    baseline_image_sha256 = baseline_log.get("image_sha256", "N/A")
    summary_image_sha256 = summary_log.get("image_sha256", "N/A")

    return {
        "baseline_sha256": baseline_sha256,
        "summary_sha256": summary_sha256,
        "baseline_time": baseline_time,
        "summary_time": summary_time,
        "baseline_image_sha256": baseline_image_sha256,
        "summary_image_sha256": summary_image_sha256,
        "baseline_raw_id": baseline_log.get("raw_id", "N/A"),
        "summary_raw_id": summary_log.get("raw_id", "N/A"),
        "baseline_qa": baseline_qa,
        "summary_qa": summary_qa
    }

def write_output_file(data_list):
    """写入TSV文件"""
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        # 写表头
        f.write("组别\t基线视频SHA256\t现成skill视频SHA256\t基线耗时(s)\t现成skill耗时(s)\t基线图像SHA256\t现成skill图像SHA256\t基线raw_id\t现成skillraw_id\t基线抽帧记录\t现成skill抽帧记录\n")
        for row in data_list:
            # 确保所有字段存在，缺失用空字符串代替
            f.write(f"{row.get('组别', '')}\t{row.get('baseline_sha256', '')}\t{row.get('summary_sha256', '')}\t{row.get('baseline_time', '')}\t{row.get('summary_time', '')}\t{row.get('baseline_image_sha256', '')}\t{row.get('summary_image_sha256', '')}\t{row.get('baseline_raw_id', '')}\t{row.get('summary_raw_id', '')}\t{row.get('baseline_qa', '')}\t{row.get('summary_qa', '')}\n")

def main():
    # 用于存储所有记录
    records = []

    # 遍历所有组别（假设从0到9，或根据实际目录调整）
    for group in range(10):  # 示例：0-9，可根据实际文件夹数量修改
        baseline_dir = f"{BASELINE_DIR}/{group}/guided/01"
        summary_dir = f"{SUMMARY_DIR}/{group}/guided/01"

        # 检查目录是否存在
        if not (os.path.exists(baseline_dir) and os.path.exists(summary_dir)):
            continue

        baseline_video = f"{baseline_dir}/movie.mp4"
        summary_video = f"{summary_dir}/movie.mp4"

        baseline_log = f"{baseline_dir}/log.json"
        summary_log = f"{summary_dir}/log.json"

        baseline_qa = f"{baseline_dir}/score_qa/qa.json"
        summary_qa = f"{summary_dir}/score_qa/qa.json"

        # 验证文件存在
        if not (os.path.exists(baseline_video) and os.path.exists(summary_video)):
            continue

        # 提取信息
        baseline_log_info = extract_log_info(baseline_log)
        summary_log_info = extract_log_info(summary_log)

        baseline_qa_info = extract_qa_info(baseline_qa)
        summary_qa_info = extract_qa_info(summary_qa)

        # 构建记录
        record = {
            "组别": str(group),
            "baseline_sha256": get_video_sha256(baseline_video),
            "summary_sha256": get_video_sha256(summary_video),
            "baseline_time": baseline_log_info.get("elapsed_seconds", "N/A"),
            "summary_time": summary_log_info.get("elapsed_seconds", "N/A"),
            "baseline_image_sha256": baseline_log_info.get("image_sha256", "N/A"),
            "summary_image_sha256": summary_log_info.get("image_sha256", "N/A"),
            "baseline_raw_id": baseline_log_info.get("raw_id", "N/A"),
            "summary_raw_id": summary_log_info.get("raw_id", "N/A"),
            "baseline_qa": baseline_qa_info,
            "summary_qa": summary_qa_info
        }

        records.append(record)

    # 写入文件
    write_output_file(records)

    print(f"✅ 已生成核验文件：{OUTPUT_PATH}")

if __name__ == "__main__":
    main()
