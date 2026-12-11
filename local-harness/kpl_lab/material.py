from pathlib import Path
import json

w = Path(__file__).resolve().parents[2]

def load_case(n, mode, model):
    nn = f'{int(n):02d}'
    case_path = w / '_work' / 'cases' / (nn + '.json')
    with open(case_path, 'r', encoding='utf-8-sig') as f:
        case = json.load(f)
    title_key = str(int(n))
    with open(w / '_work' / 'titles.json', 'r', encoding='utf-8-sig') as f:
        titles = json.load(f)
    case['title'] = titles.get(title_key, '')
    case['question'] = titles.get(title_key, '')
    share = w / '纯净harness构建成绩' / '自主选法' / '共同输入'
    image_path = str(share / (nn + '.jpg'))
    if mode == 'auto':
        model_dir = share
    elif '8b' in model:
        model_dir = w / '_work' / '8b' / 'model'
    else:
        model_dir = w / '_work' / 'model'
    model_path = model_dir / (nn + '.json')
    with open(model_path, 'r', encoding='utf-8-sig') as f:
        model_data = json.load(f)
    case['input_text'] = model_data['input_text']
    from kpl_lab.clean_case import sanitize
    return sanitize(case,image_path,model_data['input_text'],titles[title_key])

def direct_rows(n):
    nn = f'{int(n):02d}'
    case_observations = []
    econ_path = w / '_work' / 'econ' / (nn + '.json')
    if econ_path.exists():
        with open(econ_path, 'r', encoding='utf-8-sig') as f:
            econ_data = json.load(f)
        case_observations.extend(econ_data)
    return case_observations
