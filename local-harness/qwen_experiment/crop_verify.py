import json
from pathlib import Path
from local_harness import Registry
from kpl_lab.one_row import one_row
from kpl_lab.source_fields import source_fields
from kpl_lab.build_point import build_point

def verify(n, row):
    sha = row['sha256']
    mf = f'experiment_bootstrap/{n}.manifest.json'
    receipt = f'qwen_experiment/active_economy_readings/{n}/{sha}'
    logs_dir = f'qwen_experiment/active_economy_readings/{n}/{sha}'
    ocr_path = f'qwen_experiment/active_ocr/{n}/{sha}.json'

    read = lambda p: json.loads(Path(p).read_text(encoding='utf-8-sig'))
    row = row  # 保留传入的 row 参数，不再读取 manifest
    d = read(ocr_path)
    assert d['sha256'] == sha
    logs = [read(Path(logs_dir)/s/'log.json') for s in ['4','8']]
    assert all(x['inputs'][0]['image_sha256'] == sha for x in logs)
    assert len({x['model'] for x in logs}) == 2
    answers = [json.loads(x['raw']['choices'][0]['message']['content']) for x in logs]
    r = Registry()
    r.add_tool('scoreboard_words', 'Local OCR at the actual scoreboard', {'type': 'object'}, source_fields)
    oc = json.loads(r.invoke('scoreboard_words', dict(rows=[one_row(u) for u in (d.get('rows') or [])])))
    from qwen_experiment.crop_word import crop_word
    boxes = read('experiment_bootstrap/1177.response.txt')
    for side in ('left','right'):
        oc[side] = crop_word(Path('qwen_experiment/active_crop_ocr') / n / sha / side, sha, boxes[side])
    r.add_tool('validate_reading', 'Require two readers and matching direct OCR', {'type': 'object'}, build_point)
    return r.invoke('validate_reading', dict(row=row, h4=answers[0], h8=answers[1], ocr=oc, ids=[x['raw']['id'] for x in logs]))
