import pandas as pd

def generate_observations_report(data):
    """
    读取观测数据，输出带表头的TSV格式，包含每条记录的：
    - 时间戳 (t)
    - 时钟 (clock)
    - 左边总击杀 (左总数)
    - 右边总击杀 (右总数)
    - 差值 (左总数 - 右总数)
    - 左边从起点差值 (左总数 - 起点左)
    - 右边从起点差值 (右总数 - 起点右)
    - 区间差值 (左边从起点差值 - 右边从起点差值)
    """
    # 假设 data 是一个列表，每一项是 [t, clock, kills_left, kills_right]
    # 注意：实际 API 数据结构可能为：[t, clock, kills]，其中 kills 是 [左, 右] 的列表
    # 本程序按真实 API 接口设计：读取 kpl_lab.material.load_case(...)['observations']
    # 每条记录结构：[t, clock, kills]，其中 kills = [kills_left, kills_right]
    
    # 存储所有观测数据，用于计算起点
    observations = []
    total_obs = len(data)
    if total_obs == 0:
        return pd.DataFrame(columns=["t", "clock", "左总数", "右总数", "左总数-右总数", "左总数-起点左", "右总数-起点右", "(左总数-起点左)-(右总数-起点右)"])

    # 初始化起点值
    start_left = data[0][2][0]
    start_right = data[0][2][1]
    
    # 构造每一行的数据
    for i, obs in enumerate(data):
        t = obs[0]
        clock = obs[1]
        kills_left = obs[2][0]
        kills_right = obs[2][1]
        
        # 计算差值
        total_diff = kills_left - kills_right
        left_from_start = kills_left - start_left
        right_from_start = kills_right - start_right
        interval_diff = left_from_start - right_from_start
        
        observations.append([
            t, clock, kills_left, kills_right, total_diff,
            left_from_start, right_from_start, interval_diff
        ])

    # 转为 DataFrame 并输出 TSV 格式
    df = pd.DataFrame(observations, columns=[
        "t", "clock", "左总数", "右总数", "左总数-右总数", 
        "左总数-起点左", "右总数-起点右", "(左总数-起点左)-(右总数-起点右)"
    ])
    
    return df

# 实际 API 调用示例（需用户自行集成）
# 注意：以下为模拟 API 读取，实际使用时替换为真实数据源
def example_api_call():
    """模拟从 kpl_lab.material.load_case(...) 获取数据"""
    # 模拟数据
    data = [
        [0.0, 0, [0, 0]],      # 起点
        [1.0, 100, [1, 0]],    # 第一条记录
        [2.0, 200, [2, 1]],    # 第二条记录
        [3.0, 300, [3, 2]],    # 第三条记录
    ]
    return data

# 主程序入口
if __name__ == "__main__":
    # 模拟真实数据输入（实际调用中应替换为真实数据源）
    raw_data = example_api_call()
    
    # 生成报告
    df_report = generate_observations_report(raw_data)
    
    # 输出 TSV（可复制粘贴到文件或用于进一步处理）
    tsv_content = df_report.to_csv(sep='\t', index=False)
    print(tsv_content)
    
    # 可选：保存为文件
    # df_report.to_csv("observations_report.tsv", sep='\t', index=False)
