import json,sys,math,hashlib,random,datetime
from pathlib import Path
G=Path(__file__).resolve().parent
W=G.parent
ROOT=W.parent
sys.path.insert(0,str(W/'astra'))
from source_pts import source_times,at_or_after
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rel(p):return p.relative_to(ROOT).as_posix()
S=[
['10:29 WB先增一击（9:4或从8:4起）','10:31上海追一击，顶栏9:5','从区间起点两队各+1／扳回','在10:31已抵消这次交换差','最末顶栏仍各+1／交换已平','末帧横幅再击败乔兮，顶栏尚待刷新或说明两类证据之别'],
['12:38双方37.9k持平或稍前北京领先的有时点原读数','12:40北京38.0k、上海38.3k或上海领先0.3k','明确青年队上海由落后转为领先','首次可证时钟12:40（可给到持平后转折）','结尾上海经济领先','13:10领先1.8k或继续压到北京水晶前等有据后果'],
['08:35河岸草口双方接触','08:55上海回中塔、北京向己侧收；允许引用输入中明确可见的塔侧地标','从草口转至上海中塔侧；若不可见可限于终点定位','区分当下落位和前次接触，不要求08:38','上海退至中塔或塔侧','北京收回己侧／双方已拉开'],
['04:38起点1:2或04:41后1:3','05:12终点总比分4:4','总比分由WB领先至05:12被追平／按明示端点给出正确持续时间','能区分总比分与区间变化（JDG+3、WB+2或等价说明）','JDG追平总击杀，WB先手优势消失','说明局部越塔后收益被追回／末段边线或全图范围'],
['13:35队员已入水晶侧、炮车尚后','13:18墙外同框或13:55水晶前队员输出，注明可见对象','队员相对兵线先后、同地点关系可复核','最后的兵线断言符合可见范围；允许说明末帧无法定位','JDG队员已压到水晶前','末帧输出与兵线是否可见有界定，或有据说明机动作战结果'],
['07:50顶栏2:1或区间起点有据','08:20 WB6:2 JDG或区间各+4/+1','WB新增4与JDG新增1或等价过程','WB净多3次','WB转向中路／中河口','带着净3次的交换优势或有据说明转线结果'],
['09:57或10:09 WB资源2','10:21 WB资源3或有据表述计数新值','同一队同类计数2→3','WB新增1个（暗影暴君）','资源归WB','说明目标已兑现或龙坑争夺的攻守结果'],
['11:19 JDG资源2','11:29或11:39 JDG资源3','同队同类计数2→3','JDG新增1个（暗影主宰）','主宰归JDG','说明争夺结果或有据的后续状态'],
['16:10水晶前接战','16:25光束已可见；明确首见须核16:24','给出相关起止动作而非误用末一段间隔','按输入取样至16:25为15秒；明确按首见为14秒（16:24）亦可','JDG已将进攻推进至水晶／终局','与接战相连的时长或终局动作交代清晰'],
['04:03起点JDG1:0 WB或双方新增0','04:33 JDG1:2 WB或各自增量可对应','JDG新增0、WB新增2或等价','WB净多2次','WB获得本段人员交换优势','区分英雄交换与资源／说明河道、野区追击等有据局势'],
['06:13或己方输入的相应时点JDG先增1','06:23 WB已回击，区间各+1','先手JDG一度净+1','末段各增1、交换净0','JDG未把第一击延续为交换优势','终点对方回击归零或同阶段有据的攻守动作'],
['10:17双方各5存活或10:41 WB5/JDG3','10:59 WB4/JDG1存活','正确比较全队存活人数','WB多3人','WB保有更多存活队员','按可见对象描述转中，避免把全队存活等同到场'],
['11:55边线围攻','12:07推塔或11:55–12:07两个动作连贯；击杀时钟可补','按围攻至推塔两个端点','12秒，全段非最后2秒','WB沿边线完成推塔','说明减员转推塔或全段耗时与动作'],
]
ALT='可用名称相同或证实的等价方法；换用简表方法须同样回答该攻守问题，按同一阶段的输入、独立结果和可见范围检查。'
def main():
    assert not (G/'freeze.json').exists()
    rng=random.SystemRandom()
    order=['4B','8B'] if rng.randrange(2) else ['8B','4B']
    cards={};manifest={};codes={};blind={}
    for i in range(1,14):
        k=f'{i:02}';a=read(W/f'astra/analysis/{k}.json');c=read(W/f'cases/{k}.json')
        pts=source_times(i); recs={}; files={};sources=[]
        for j,label in enumerate(order if i%2 else order[::-1]):
            p=(W/('model' if label=='4B' else '8b/model')/f'{k}.json');d=read(p)
            code=''.join(rng.sample('ABCDEFGHJKLMNPRSTUVXYZ2346789',5))
            raw=d['raw_response']
            blind[code]=raw;recs[label]=d;codes[code]=label
            f=next((ROOT/'可视化分析结果'/label).glob(k+'_*.mp4'))
            h=sha(f);assert h==read(W/f'labels/{label}/{k}.json')['sha256']
            files[code]={'answer_path':rel(p),'answer_sha':sha(p),'raw_sha':hashlib.sha256(raw.encode()).hexdigest(),'video_path':rel(f),'video_sha':h}
        d=recs['4B'];d8=recs['8B']
        assert d['input_text']==d8['input_text']
        assert [(o['source_seconds'],o['input_jpeg_sha256']) for o in d['frames']]==[(o['source_seconds'],o['input_jpeg_sha256']) for o in d8['frames']]
        inputs=json.JSONDecoder().raw_decode(d['input_text'].split('逐帧记录\n')[-1])[0]
        econ={o['t']:o for o in read(W/f'econ/{k}.json')+c['observations']}
        snapshots=[]
        for o in a['observations']:
            t=o['t'];e={**econ.get(t,{}),**o};pp=at_or_after(pts,t)
            film=max(0,min((c['end']-c['start'])*2,math.ceil((pp-c['start'])*50-1e-6)/25))
            if t==c['start']:film=0
            snapshots.append(dict(t=t,pts=pp,sec=film,**{f:e.get(f) for f in ('clock','gold','kills','landmarks','result','note')}))
        piv=next(o for o in snapshots if abs(o['t']-a['turning_t'])<.000001)
        phase=[snapshots[0],piv,snapshots[-1]]
        if piv==snapshots[-1]:phase[1]=next(o for o in snapshots if o['clock']=='04:52')
        obs=S[i-1];typ='最多60字' in d['input_text']
        m={'M1':['攻守对象可识别','问题变化与原题一致'],'M2':['一个简表原名','输入可得且解答本题'],'M3':obs[:2],'M4':obs[2:4],'M5':obs[4:6],'M6':['证据限制具体且适用于本段','其他未归项的额外断言均有据'],'M7':['整段纯JSON对象可解析','五字段齐全','caption不超过25字']+(['evidence为一句字符串且不超过60字'] if typ else [])}
        v1=['同轴单位队名和线型、局内钟可辨']+[f"{o['clock']} {side}总经济 {g}k（被遮挡按缺值处理；有时刻的合法快照可用）" for o in phase for side,g in zip(c['teams'],o['gold'] or [None,None])]
        if i in (7,8):v1+=['横幅遮挡的一侧留空或断线','另一侧仍显示最新可读经济']
        v3=['方法原名和适配理由','输入与步骤可复核','关键帧图形／标注指出对象与方向','阶段结果可复算且无独立错数']
        v4=['底图方向、队名图例与队色','转折前蓝方地标','转折前红方地标','转折后蓝方地标','转折后红方地标','现位与上次位置／时刻、撤销或重叠处理']
        v5=['团前攻守问题或实况','转折处的攻守关系','末帧实际收益与范围','额外断言均有据']
        v6=['数据与原画在登记转折先后次序正确','地图／方法随比赛推进，历史快照标清','原声速度、末帧静音定格同步']
        if i in (7,8,9):v6+=['横幅遮挡／终局切换时更新与撤除']
        v={'V1':v1,'V2':[o['clock']+'十个可辨行及快照时刻' for o in c['rosters']],'V3':v3,'V4':v4,'V5':v5,'V6':v6,'V7':['静音读清经济、方法、地标与关键画面','1080p视音轨可解码','文件名和常驻型号可辨']}
        ref=next((ROOT/'可视化分析结果/Astra-6.2-Ultra').glob(k+'_*.mp4'));hr=sha(ref)
        assert hr==read(W/f'astra/media/{k}.json')['sha256']
        src=ROOT/'比赛回放选材'/c['source']
        cards[k]=dict(order=list(files),title=c['title'],question=c['question'],teams=c['teams'],source=rel(src),start=c['start'],end=c['end'],method=a['method'],alternative=ALT,model_opportunities=m,film_opportunities=v,phase=[o['t'] for o in phase],snapshots=snapshots,rosters=c['rosters'],source_evidence=a['frames'],conclusion=a['conclusion'],input=inputs,input_frames=d['frames'],input_text=d['input_text'])
        manifest[k]=dict(standard=rel(ref),standard_sha=hr,standard_analysis_sha=sha(W/f'astra/analysis/{k}.json'),source=rel(src),submissions=files,prompt_sha=hashlib.sha256(d['input_text'].encode()).hexdigest())
    write(G/'cards.json',cards);write(G/'key.json',codes);write(G/'answers.json',blind)
    write(G/'freeze.json',dict(time=datetime.datetime.now().astimezone().isoformat(),rules_sha=sha(ROOT/'评分细则.txt'),cards_sha=sha(G/'cards.json'),files=manifest))
if __name__=='__main__':main()
