from kpl_lab.vision import ask_images
from pathlib import Path
from local_harness import Registry

def observe(model, jpeg, out_dir, label):
    r = Registry()
    r.add_tool('see', '观察实际像素', {'type': 'object'}, ask_images)
    
    prompt = f"请观察图像并抄录实际可见内容，对读不清处标注为‘纯黑明确写空白’。"
    prompt += f"根据标签 {label} 输出，仅包含 observed 和 unreadable 两个字段。"
    prompt += f"标签映射：V1经济 V2面板 V3指标 V4地图 V5字幕 V6时序 V7可读性"
    prompt += "不要伪造内容，不要传标准答案，不要返回其他信息。"
    
    result = r.invoke('see', dict(model=model, prompt=prompt, images=[str(jpeg)], log_path=str(out_dir)))
    
    # 确保输出目录存在
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    
    # 保存原始字符串到 observation.txt
    obs_file = out_dir / "observation.txt"
    with open(obs_file, 'w', encoding='utf-8') as f:
        f.write(result)
    
    # 返回原始字符串（实际是返回模型的原始输出）
    return result
