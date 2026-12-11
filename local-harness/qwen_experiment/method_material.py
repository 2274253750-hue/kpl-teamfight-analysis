import os

def method_material(size, n):
    # 构建原始文本路径
    raw_path = f"qwen_experiment/runs/initial/{size}/auto/{n}/raw.txt"
    
    # 检查文件是否存在
    if not os.path.exists(raw_path):
        raise FileNotFoundError(f"文件 {raw_path} 不存在，无法加载原始文本。")
    
    # 读取原始文本
    with open(raw_path, 'r', encoding='utf-8') as f:
        raw_text = f.read().strip()
    
    # 返回三元组：input_text, image, raw_text
    # 注意：image 为 None（因为题目未提供图像路径或相关数据）
    # input_text 与 raw_text 相同（因为题目未指定 input_text 的特殊处理）
    from kpl_lab.material import load_case
    c = load_case(n, 'auto', size + 'b')
    return c['input_text'], c['image'], raw_text
