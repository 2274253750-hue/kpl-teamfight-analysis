import json
from pathlib import Path
p=Path('_work/cases/01.json')
d=json.loads(p.read_text('utf-8')); d['steps']='以10:17顶栏8比4为起点，分别减出当前两队新增击杀，再作差。末帧将先出现的击败横幅单列，等待顶栏刷新。'
d['observations'][-1].update(note='上海小泽在北京下半野区击败乔兮。横幅已出，顶栏仍停在9比5。',result='顶栏各+1；另见小泽击败乔兮，待顶栏刷新')
p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
