import datetime,hashlib,json
from fractions import Fraction as F
from collections import Counter,defaultdict
from pathlib import Path
from decimal import Decimal,ROUND_HALF_UP,localcontext
from freeze import G,ROOT,read,write,sha

dest=ROOT/'纯净harness构建成绩'
W={**dict(zip(['M'+str(i) for i in range(1,8)],[10,15,25,20,15,10,5])),**dict(zip(['V'+str(i) for i in range(1,8)],[18,7,22,18,15,12,8]))}
names=dict(zip(W,['攻守问题','方法选择','原始证据','处理结果','攻守结论','证据边界','输出约定','双方总经济','个人经济榜','二次处理','活动区地图','攻守解释','时序同步','静音可读与交付']))
models=['4B','8B']
frozen=read(G/'freeze.json');cards=read(G/'cards.json');key=read(G/'key.json')
first={k:read(G/f'r1{k.lower()}.json') for k in 'MV'}
second={k:read(G/f'r2{k.lower()}.json') for k in 'MV'}
decisions={k:read(G/f'decisions_{k.lower()}.json') for k in 'MV'}
raw=read(G/'answers.json')
tech=read(G/'technical.json')
def fmt(x,signed=False):
    with localcontext() as ctx:
        ctx.prec=35
        value=(Decimal(x.numerator)/Decimal(x.denominator)).quantize(Decimal('0.1'),rounding=ROUND_HALF_UP)
    return ('+' if signed and value>0 else '')+format(value,'f')
def av(arr):return sum(arr,F())/len(arr)
def md(path,text):
    path.write_text('\n'.join(text)+'\n',encoding='utf-8-sig')
def table(headers,rows):
    def row(items):return '| '+' | '.join(str(x).replace('|','／').replace('\n',' ') for x in items)+' |'
    return [row(headers),row(['---']*len(headers)),*[row(q) for q in rows]]
def wt(k,row):
    if row=='V1' and not cards[k]['rosters']:return 25
    if row=='V2' and not cards[k]['rosters']:return 0
    return W[row]
def ref(k,code,kind):return frozen['files'][k]['submissions'][code]['answer_sha' if kind=='M' else 'video_sha']
def frame_line(o):
    return f"{o['clock']}／源帧PTS {o['pts']:.6f}秒／标准片 {o['sec']:.2f}秒"
totals={};points={};loss={};audit={};checks={t:[0,0] for t in 'MV'}
for k,c in cards.items():
    audit[k]={}
    for code in c['order']:
        model=key[code]; totals[k,model]={}
        audit[k][model]={}
        for t in 'MV':
            one=first[t][k][code];two=second[t][k][code];final=decisions[t].get(k,{}).get(code,{})
            ops=c['model_opportunities' if t=='M' else 'film_opportunities']
            sumpts=F();loss[k,model,t]=[];rec={}
            for row,opts in ops.items():
                w=wt(k,row)
                assert len(opts)==len(one[row])==len(two[row])
                assert w or not opts
                levels=[]
                for j,opt in enumerate(opts,1):
                    ident=f'{row}.{j}'; gr1=one[row][j-1];gr2=two[row][j-1]
                    checks[t][0]+=1;checks[t][1]+=int(gr1!=gr2)
                    res=final.get(ident)
                    assert gr1==gr2 or res,(k,code,ident)
                    value=res['grade'] if res else gr1
                    level=F(str(value));assert level in (0,F(1,2),1) or row=='V2' and 0<=level<=1
                    basis=res['reason'] if res else one['notes'].get(ident) or two['notes'].get(ident) or ''
                    assert level==1 or basis.strip(),(k,code,ident)
                    deduction=F(w,len(opts))*(1-level)
                    rec[ident]={'检查机会':opt,'初判甲':gr1,'初判乙':gr2,'裁定':value,'扣分精确值':str(deduction),'裁定或扣分依据':basis}
                    if level<1:loss[k,model,t].append((ident,opt,level,deduction,basis))
                    levels.append(level)
                pts=F(w)*av(levels) if levels else F()
                points[k,model,row]=pts
                sumpts+=pts
            totals[k,model][t]=sumpts
            assert 100-sumpts==sum((d[3] for d in loss[k,model,t]),F())
            audit[k][model][t]=dict(代号=code,封存SHA256=ref(k,code,t),检查记录=rec,精确总分=str(sumpts))

assert sha(ROOT/'评分细则.txt')==frozen['rules_sha']
assert sha(G/'cards.json')==frozen['cards_sha']
assert len(tech)==26 and all(q['av'] and q['decoded'] for q in tech.values())
def avg(t,model,group=None):
    return av([totals[k,model][t] for k in (group or cards)])
def comparison(t):
    diffs=[totals[k,'8B'][t]-totals[k,'4B'][t] for k in cards]
    return [sum(op(x) for x in diffs) for op in (lambda x:x>0,lambda x:x==0,lambda x:x<0)]
def compiled_sum():
    lines=['# 纯净 harness 构建成绩','',
      'Qwen3-VL 4B 与 8B｜13 段 KPL 官播团战｜2026 年 11 月 22 日','',
      '标准答案为同编号 Codex · GPT-6.2 Astra · Ultra。模型原答分 M 用于比较两种模型正式调用的输出，交付成片分 V 反映模型、编审和渲染共同交付的效果。两项各自满分 100 分。','',
      '## 两组成绩','']
    lines+=table(['成绩','4B 均分','8B 均分','平均配对差（8B−4B）','8B 高／同分／4B 高'],[[t+' · '+('模型原答' if t=='M' else '交付成片'),fmt(avg(t,'4B')),fmt(avg(t,'8B')),fmt(avg(t,'8B')-avg(t,'4B'),True),'／'.join(map(str,comparison(t)))] for t in 'MV'])
    lines+=['','每段等权。配对差、胜平负和分类统计使用未舍入成绩，显示到一位小数。','',
       '[4B 逐片评分及扣分依据](4b/逐片评分.md)　｜　[8B 逐片评分及扣分依据](8b/逐片评分.md)　｜　[复核数据与文件摘要](评分复核数据.json)','',
       '## 逐片对照','']
    lines+=table(['段','攻守问题','4B 原答','8B 原答','原答差','4B 成片','8B 成片','成片差'],[[k,c['question'],fmt(totals[k,'4B']['M']),fmt(totals[k,'8B']['M']),fmt(totals[k,'8B']['M']-totals[k,'4B']['M'],True),fmt(totals[k,'4B']['V']),fmt(totals[k,'8B']['V']),fmt(totals[k,'8B']['V']-totals[k,'4B']['V'],True)] for k,c in cards.items()])
    lines+=['','## 哪些能力造成差距','',
        '表内数值是每项对 100 分总成绩的平均贡献。“扣分片数”指该项出现至少一次扣分的片段数。个人经济榜仅第 02 段适用，其他 12 段的 V2 权重按细则转入 V1。','']
    for t in 'MV':
        lines+=['### '+('模型原答' if t=='M' else '交付成片'),'']
        rows=[]
        for row in [r for r in W if r[0]==t]:
            weights=[wt(k,row) for k in cards];ps={m:av([points[k,m,row] for k in cards]) for m in models}
            counts=[sum(points[k,m,row]<wt(k,row) for k in cards) for m in models]
            rows.append([row+' '+names[row],fmt(av(weights)),fmt(ps['4B']),fmt(ps['8B']),fmt(ps['8B']-ps['4B'],True),f'{counts[0]}／{counts[1]}'])
        lines+=table(['分项','平均适用满分','4B','8B','8B−4B','扣分片数 4B／8B'],rows)+['']
    lines+=['## 按团战分析方法比较','']
    methods=defaultdict(list)
    for k,c in cards.items():methods[c['method']].append(k)
    lines+=table(['简表方法','编号','4B 原答','8B 原答','4B 成片','8B 成片'],[[meth,'、'.join(group),*[fmt(avg(t,m,group)) for t in 'MV' for m in models]] for meth,group in methods.items()])
    lines+=['','## 哪些失分值得回看','']
    for nm,t in [('原答','M'),('成片','V')]:
        delta=lambda k:totals[k,'8B'][t]-totals[k,'4B'][t]
        for direction,k in [("8B 较高",max(cards,key=delta)),("4B 较高",min(cards,key=delta))]:
            if delta(k)==0 or (direction.startswith('8') and delta(k)<0) or (direction.startswith('4') and delta(k)>0):continue
            lower='4B' if delta(k)>0 else '8B';issues=sorted(loss[k,lower,t],key=lambda z:-z[3])
            lines.append(f"- {nm}第 {k} 段，{direction}，相差 {fmt(abs(delta(k)))} 分。{lower} 的关键扣分依据为{issues[0][4]}")
    lines+=['','## 复核与解释','',
        f"- 两组每段的正式请求文字和三张输入图的 SHA-256 逐一相同，共 39 个对应输入帧。Astra 额外补采的原帧用于检验对“首次”等事实的明确断言。各组原答仅采用正式调用的 raw_response。",
        f"- 两位评阅者独立登记每个机会。M 共 {checks['M'][0]} 项次，其中 {checks['M'][1]} 项初判档位不一致；V 共 {checks['V'][0]} 项次，其中 {checks['V'][1]} 项不一致。独立初判、逐项裁决和源帧定位均收录在复核数据中。此处的评阅者为本次任务中独立执行的 AI 评阅代理。",
        '- 26 个最终 MP4 均已重新完整解码核实 H.264 1080p、25 帧/秒和 AAC 音轨。另行提取实际导出帧，复核团前、转折、片尾、个人榜刷新及同秒计数变化。画面右上或片头条保留了型号，因此成片复核采用交替顺序；原答采用随机代号。',
        '- 第 10 段答案卡转抄的顶栏基数经复核更正为 04:03 的 0 比 0、04:33 的 0 比 2；第 02 段删除一处无关误字，两组使用同一修订。第 09 段的 15 秒可描述 16:10 到 16:25 两个已取样画面；明确声称首次出现光束时，以 16:24 的原帧为准。',
        '- 满分表示在这些预先约定的检查机会上通过。比较范围是本批 13 段官播、该提示词和相同输入的纯净 local-harness 调用。分数差异应结合上述具体项目阅读。']
    md(dest/'两组成绩对比.md',lines)

def detailed(m):
    other='8B' if m=='4B' else '4B'
    lines=[f'# Qwen3-VL {m}｜逐片评分','',
      f'13 段等权平均：模型原答 **{fmt(avg("M",m))} / 100**，交付成片 **{fmt(avg("V",m))} / 100**。','',
      '[返回两组成绩对比](../两组成绩对比.md)　｜　[逐项档值与裁决数据](../评分复核数据.json)','',
      '两张分项表按“实得／适用满分”列示。扣分表中每行对应一个独立检查机会，0、0.5、1 为档值。逐项扣分显示到一位小数，总分用精确值计算。','']
    for k,c in cards.items():
        code=next(x for x in c['order'] if key[x]==m)
        lines.extend([f"## {k}　{c['title']}",'',f"**原答 M {fmt(totals[k,m]['M'])}　｜　成片 V {fmt(totals[k,m]['V'])}**",'',
           '攻守问题：'+c['question'],'','Astra 标准：'+c['conclusion'],''])
        pha=next((o for o in c['snapshots'] if o['t']==c['phase'][1]),c['snapshots'][0])
        lines+=['参考定位：'+frame_line(pha)+'。','',
          f"[正式原答](../../{frozen['files'][k]['submissions'][code]['answer_path']})　｜　[本版成片](../../{frozen['files'][k]['submissions'][code]['video_path']})　｜　[Astra 标准片](../../{frozen['files'][k]['standard']})",'']
        for t in 'MV':
            lines+=['### '+('模型原答' if t=='M' else '交付成片'),'']
            keys=[row for row in W if row.startswith(t)]
            lines+=table(keys,[[fmt(points[k,m,r])+f'／{wt(k,r)}' if wt(k,r)>0 else '不适用' for r in keys]])+['']
            rows=loss[k,m,t]
            if rows:
                lines+=table(['错误号','检查项','档值','扣分','候选证据与标准差异'],[[f'{k}-{m}-{ident}',names[ident.split('.')[0]]+' · '+opt,('0.5' if grade==F(1,2) else str(grade)),fmt(ded),why] for ident,opt,grade,ded,why in rows])+['']
            else:
                lines+=['该部分所有适用检查机会均通过。','']
        lines+=['逐项满分代号见[分类汇总](../两组成绩对比.md)；有效的历史快照按标注时刻判断。','']
    md(dest/m.lower()/'逐片评分.md',lines)

def evidence():
    cases={}
    for k,c in cards.items():
        cases[k]={'题目':c['question'],'方法':c['method'],'可接受替代':c['alternative'],'标准结论':c['conclusion'],
                  '阶段源秒':c['phase'],'Astra带局内钟与源帧PTS的观测':c['snapshots'],'官播证据路径':c['source_evidence'],'个人榜':c['rosters'],
                  '共同输入中的观测记录':c['input'].get('observations'),'共同输入帧摘要':c['input_frames'],'匿名评阅顺序':c['order'],
                  '原答检查机会':c['model_opportunities'],'成片检查机会':c['film_opportunities'],'评阅结果':audit[k]}
    group={'规则':'评分细则.txt｜1.0','评分细则SHA256':frozen['rules_sha'],'封存':frozen,'分项权重':W,'说明':'原答按编号随机代号读取；复核记录中的数字为机会档值。扣分与总分精确值写作分数。原始工作区中各文件的相对地址用于回查。',
            '所有初判与裁决逐项记录':cases,'原答初判扣分理由甲':{k:{i:x['notes'] for i,x in v.items()} for k,v in first['M'].items()},'原答初判扣分理由乙':{k:{i:x['notes'] for i,x in v.items()} for k,v in second['M'].items()},'成片初判扣分理由甲':{k:{i:x['notes'] for i,x in v.items()} for k,v in first['V'].items()},'成片初判扣分理由乙':{k:{i:x['notes'] for i,x in v.items()} for k,v in second['V'].items()},'第三方裁决':decisions,'完整解码与静音停帧收据':tech}
    write(dest/'评分复核数据.json',group)
if __name__=='__main__':
    compiled_sum()
    for m in models:detailed(m)
    evidence()
    print({m:{t:fmt(avg(t,m)) for t in 'MV'} for m in models},checks)
