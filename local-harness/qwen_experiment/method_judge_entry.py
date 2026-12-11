import os
from pathlib import Path
from local_harness import Registry
from kpl_lab.material import load_case
import kpl_lab.judge_vision as j
from qwen_experiment.method_rating_adapter import FORMAT

def method_material(size, n):
    # 构建原始文本路径
    raw_path = f"qwen_experiment/runs/initial/{size}/auto/{n}/raw.txt"
    
    # 检查文件是否存在
    if not os.path.exists(raw_path):
        raise FileNotFoundError(f"文件 {raw_path} 不存在，无法加载原始文本。")
    
    # 读取原始文本
    with open(raw_path, 'r', encoding='utf-8') as f:
        raw_text = f.read().strip()
    
    # 加载案例信息
    c = load_case(n, 'auto', size + 'b')
    
    # 构建完整prompt，包含两个裁判的响应、评分标准、输入文本和原始文本
    prompt = '\n'.join([
        Path('experiment_bootstrap').joinpath('870.response.txt').read_text(encoding='utf-8-sig'),
        Path('experiment_bootstrap').joinpath('888.response.txt').read_text(encoding='utf-8-sig'),
        Path('experiment_bootstrap').joinpath('870.rubric.txt').read_text(encoding='utf-8-sig'),
        c['input_text'],
        raw_text
    ])
    
    # 创建并配置裁判工具
    r = Registry()
    r.add_tool('method', '独立选法复评', {'type': 'object'}, j.ask_images)
    
    # 执行复评
    result = r.invoke('method', dict(
        model='qwen3-vl:' + sys.argv[1] + 'b-instruct-q4_K_M',
        prompt=prompt,
        images=[c['image']],
        log_path='qwen_experiment/method_grades_quote_recheck/' + size + '/auto/' + n + '/' + sys.argv[1]
    ))
    
    # 返回复评结果
    return result
