import pathlib,json
base=pathlib.Path('_work')
new={
7:[
(312,'10:01',[29.5,29.2],[0,2],[[[.52,.71],[.56,.84],[.98,.83]],[]],['暴君坑外与边线','末见09:57｜下河道入口'],'蓝方视野亮起，坑口暂未显示WB头像。','WB 2－2＝0个'),
(314,'10:05',[29.6,29.3],[0,2],[[[.62,.74],[.91,.70]],[[.68,.44],[.68,.60],[.77,.68]]],['暴君坑南侧及东岸','下河道至坑口'],'官播切到红方视野，两队头像在暴君坑口重叠。','WB 2－2＝0个')],
8:[
(353,'11:23',[33.5,33.3],[0,2],[[[.24,.40],[.50,.35]],[[.30,.31],[.40,.24]]],['主宰坑南侧','主宰坑北侧'],'JDG龙形计数先升到3，两队此时仍为0比2。','JDG 3－2＝1个')],
9:[
(502,'16:19',[53.0,47.8],[4,3],[[[.78,.09]],[[.88,.09],[.95,.07]]],['水晶平台','泉水方向'],'顶栏从3比3变成4比3，JDG取得水晶战首个击杀。','16:19 红方减员｜隔2秒')]}
for n,items in new.items():
 p=base/f'cases/{n:02}.json';q=base/f'econ/{n:02}.json';c=json.loads(p.read_text(encoding='utf-8')); e=json.loads(q.read_text(encoding='utf-8'))
 for t,clock,gold,kills,zones,landmarks,note,result in items:
  c['observations']=[o for o in c['observations'] if o['t']!=t]
  c['observations'].append(dict(t=t,clock=clock,gold=gold,kills=kills,zones=zones,landmarks=landmarks,note=note,result=result))
  e=[o for o in e if o['t']!=t]
 c['observations'].sort(key=lambda o:o['t'])
 if n==9:
  o=next(o for o in c['observations'] if o['t']==504);o.update(note='JDG保持4比3，推进单位仍在水晶旁。',result='16:23 水晶旁持续推进｜隔4秒')
 p.write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding='utf-8');q.write_text(json.dumps(e,ensure_ascii=False,indent=2),encoding='utf-8')
