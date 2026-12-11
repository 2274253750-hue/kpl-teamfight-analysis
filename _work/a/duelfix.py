import json
from pathlib import Path
p=Path('_work/cases/04.json');d=json.loads(p.read_text('utf8'))
d['observations'].append(dict(t=164.5,clock='05:07',gold=[15.3,15.0],kills=[3,4],zones=[[[.08,.08]],[[.08,.08]]],landmarks=['左上边线狭口','左上边线狭口'],note='镜头切到左上边线狭口，光明与梓墨贴身交手，顶栏3比4。',result='JDG与WB各增2次，WB总击杀仍多一分'))
o=next(o for o in d['observations'] if o['t']==167);o['zones']=[[[.08,.08]],[]];o['landmarks']=['左上边线狭口','梓墨已阵亡，上次定位05:07'];d['observations'].sort(key=lambda o:o['t'])
p.write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8')
