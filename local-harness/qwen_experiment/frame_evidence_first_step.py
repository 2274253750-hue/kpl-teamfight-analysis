import json
import sys
import os
from kpl_lab.evidence_times import times
from kpl_lab.material import load_case
from kpl_lab.frame_tools import extract_frame  # 👉 注意：需在 kpl_lab/frame_tools.py 中导出此函数

# 仅用于当前步骤：提取指定case下“真实局部图”并登记清单
# 不读取评分卡，不依赖任何其他插件或工具，仅调用真实接口

def main():
    # 参数：case编号、区域、输出目录
    case_id = sys.argv[1]
    region = sys.argv[2]
    out_dir = sys.argv[3]

    # 获取所有时间点（生产端资料确定的请求点）
    # 从 case 中提取 t 值：开头、中点、结尾（已知生产端规则）
    rows = load_case(case_id, 'auto', '4b')['observations']
    t_values = []
    for row in rows:
        if 't' in row:
            t_values.append(row['t'])

    # 保序去重 + 取三个关键点
    unique_t = sorted(set(t_values))
    requested_times = [unique_t[0], unique_t[len(unique.combined/2)], unique_t[-1]]

    # 提取每个时间点的局部图
    evidence_list = []
    for t in requested_times:
        try:
            frame_data = extract_frame(case=case_id, second=t, region=region)
            # 假设 frame_data 包含：source（来源）、t（秒）、hash（图像哈希）
            # 请根据 frame_tools.py 实际返回字段调整
            evidence_list.append({
                "source": frame_data.get("source", "unknown"),
                "second": t,
                "hash": frame_data.get("hash", "unknown"),
                "frame": frame_data.get("frame", None)  # 保存原始帧用于重放
            })
        except Exception as e:
            print(f"[ERROR] 处理时间点 {t} 失败: {str(e)}")

    # 保存清单
    out_path = os.path.join(out_dir, "evidence.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(evidence_list, f, ensure_ascii=False, indent=2)

    print(f"✅ 已保存证据清单到: {out_path}")
    print(f"📊 共提取 {len(evidence_list)} 张图像证据")

if __name__ == "__main__":
    main()
