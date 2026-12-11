def check(size, mode, n, label, judge, dest):
    import kpl_lab.material
    from kpl_lab.grade_original import grade_original
    from local_harness import Registry
    from pathlib import Path
    import json
    
    lab = Path(__file__).resolve().parent
    c = kpl_lab.material.load_case(n, mode, size + 'b')
    original_answer_path = lab / 'runs' / 'initial' / size / mode / n / 'raw.txt'
    original_answer = original_answer_path.read_text(encoding='utf-8')
    opportunities_file = lab.parents[1] / '_work/grading/cards.json'
    with open(opportunities_file, encoding='utf-8-sig') as f:
        opportunities = json.load(f)
    opportunity = opportunities.get(n, {}).get('model_opportunities', {}).get(label)
    if opportunity is None:
        return None
    
    prompt = f"输入文本：{c['input_text']}；原答：{original_answer}；请只评价原答，不根据评分卡补写证据；无法核验null，逐条引用原答和时码。"
    import kpl_lab.judge_vision
    from kpl_lab.count_format import fmt
    kpl_lab.judge_vision.FORMAT = fmt(len(opportunity))
    r = Registry()
    r.add_tool('grade_original', '正式原答盲评', {'type': 'object'}, grade_original)
    return r.invoke('grade_original', {'model': f'qwen3-vl:{judge}b-instruct-q4_K_M', 'prompt': prompt, 'ops': opportunity, 'shared_image': c['image'], 'out_dir': str(dest)})
