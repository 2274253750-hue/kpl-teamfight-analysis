import pathlib,json
for n in [7,9,11]:
 p=pathlib.Path(f'_work/cases/{n:02}.json')
 d=json.loads(p.read_text(encoding='utf-8'))
 if n==7:
  o=d['observations'][1];o['zones'][1]=[];o['landmarks'][1]='末见09:57｜下河道入口';o['note']='切到蓝方视野，暴君出山。JDG在坑外现身，WB未在该帧定位。'
 if n==9:
  d['title']='兵线进场后的水晶攻防'
 if n==11:d['observations'][0]['note']='蓝方视野中，JDG在下路塔前集火，WB从河口接近。'
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
