"""Compose KPL broadcast evidence in source order and encode the Astra editions."""
import argparse
import hashlib
import io
import json
import math
import re
import subprocess
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFont

from source_pts import at_or_after, source_times

RUN = Path(__file__).resolve().parent
WORK = RUN.parent
ROOT = WORK.parent
FF = str(next((WORK / "btools").rglob("ffmpeg*.exe")))
DEST = ROOT / "可视化分析结果" / "Astra-6.2-Ultra"
BG = "#0C111A"
CARD = "#18212E"
CARD2 = "#141D29"
LINE = "#374557"
TEXT = "#F4F6F7"
MUTED = "#B7C3CF"
FAINT = "#90A0B2"
GOLD = "#F4C97A"
TEAM = ["#64D6FF", "#FF897B"]
SIGNATURE = "Codex · GPT-6.2 Astra · Ultra"
GAME = (16, 96, 1344, 756)
MAP = (1392, 477, 238, 238)
ANIMATION = 504.314167
GUIDES = {
    "区间新增击杀与交换差": ("同一次交手里，先拿到击杀的一方能保持交换优势吗？", "各队现有击杀减去开场击杀，再比两边增加的次数。"),
    "团队经济差": ("近身交锋与压塔时，经济领先一方是否改变？", "同一帧读取两队总经济，用蓝方减红方，零点表示持平。"),
    "两次交锋的地标变化": ("交手位置与防线之间的距离如何变化？", "以官播小地图为同一参照，按时序对照可见交手地标。"),
    "同一地点可见的己方队员与兵线": ("队员推进时，兵线能否在同一地点跟进？", "分别记录可辨队员与进攻兵线所在位置，再对照两者是否同地。"),
    "同队中立资源计数增量": ("争夺持续期间，哪一方的资源计数发生变化？", "同队当前资源计数减去开场计数；横幅、坑内画面用于核对归属。"),
    "推进阶段及相邻画面证据间隔": ("相邻两次已确认的推进画面，相隔多少局内秒？", "依次记录阶段与局内时钟，再用后一次时钟减去前一次。"),
    "全队存活人数差": ("河道交战后，双方还剩多少存活队员？", "逐一核对两侧状态栏，从每队五人中减去明确阵亡的人数，再比较两队。"),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".partial")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


@lru_cache(None)
def font(size, face="body"):
    path = {"body":"msyh.ttc", "bold":"msyhbd.ttc", "num":"bahnschrift.ttf", "mono":"consola.ttf"}[face]
    return ImageFont.truetype("C:/Windows/Fonts/"+path, size)


def label(d, x, y, value, size=22, color=TEXT, face="body", width=None, align="lt"):
    value = str(value)
    while width and d.textlength(value, font=font(size, face)) > width and size > 13:
        size -= 1
    d.text((x,y), value, anchor=align, font=font(size, face), fill=color)


def wrap(d, x, y, value, width, height, size=23, color=TEXT, face="body"):
    tokens=[]
    for token in re.findall(r"[+−－-]?[A-Za-z0-9]+(?:[.:][A-Za-z0-9]+)*|.", str(value), re.S):
        if token in "。，、！？：；）】》”’" and tokens and tokens[-1]!="\n":
            tokens[-1]+=token
        else:
            tokens.append(token)
    for n in range(size, 13, -1):
        lines, row = [], ""
        for token in tokens:
            if token == "\n" or (row and d.textlength(row+token,font=font(n,face)) > width):
                lines.append(row)
                row = ""
            if token != "\n":
                row += token
        if row:
            lines.append(row)
        if len(lines) * (n+7) - 7 <= height:
            break
    for j, row in enumerate(lines):
        label(d, x, y+j*(n+7), row, n, color, face)


def sec(clock):
    a,b = clock.split(":")
    return int(a)*60+int(b)


def stamp(n):
    return f"{int(n)//60:02d}:{int(n)%60:02d}"


def line_dash(d, pt, end, color, width=3, dash=8, gap=5):
    x,y = pt
    dx,dy = end[0]-x,end[1]-y
    length = math.hypot(dx,dy)
    if not length:
        return
    for k in range(0, math.ceil(length), dash+gap):
        finish = min(length,k+dash)
        d.line((x+dx*k/length,y+dy*k/length,x+dx*finish/length,y+dy*finish/length),fill=color,width=width)


def card(d, box, fill=CARD):
    d.rounded_rectangle(box,radius=12,fill=fill)


def latest(rows, t):
    return [o for o in rows if o["t"] <= t+1e-7]


def load_data(n):
    case = read(WORK / f"cases/{n:02d}.json")
    analysis = read(RUN / f"analysis/{n:02d}.json")
    case["analysis"] = analysis
    case["analysis_obs"] = sorted(analysis["observations"],key=lambda o:o["t"])
    raw = {o["t"]:dict(o) for o in read(WORK / f"econ/{n:02d}.json")}
    for row in case["observations"]:
        raw[row["t"]] = dict(row)
    maps = {o["t"]:dict(o) for o in case["observations"]}
    for row in case["analysis_obs"]:
        if "gold" in row or "kills" in row:
            record = raw.setdefault(row["t"], {"t":row["t"],"clock":row["clock"]})
            record.update({k:row[k] for k in ("gold","kills") if k in row})
        if row.get("zones") is not None and row.get("landmarks"):
            maps[row["t"]] = row
    case["readings"] = sorted([o for o in raw.values() if "gold" in o],key=lambda o:o["t"])
    case["kills"] = sorted([o for o in raw.values() if "kills" in o],key=lambda o:o["t"])
    case["maps"] = sorted(maps.values(),key=lambda o:o["t"])
    return case


def extract(c, t, vf):
    args = [FF,"-hide_banner","-loglevel","error","-ss",str(t),"-threads","2","-i",str(ROOT/"比赛回放选材"/c["source"]),
            "-frames:v","1","-vf",vf,"-threads","1","-f","image2pipe","-c:v","png","-"]
    return Image.open(io.BytesIO(subprocess.check_output(args))).convert("RGB")


def economy(d,c,rows,focus):
    card(d,(1376,96,1903,395))
    label(d,1394,111,"团队总经济",26,TEXT,"bold")
    label(d,1884,121,f"顶栏  {rows[-1]['clock']}   /   千金币",17,MUTED,align="rt")
    for i,col in enumerate(TEAM):
        x=1395+i*249
        y=164
        if i:
            line_dash(d,(x,y),(x+27,y),col,3,6,3)
            d.rectangle((x+10,y-3,x+16,y+3),fill=col)
        else:
            d.line((x,y,x+27,y),fill=col,width=3)
            d.ellipse((x+10,y-3,x+16,y+3),fill=col)
        label(d,x+34,y-10,c["teams"][i],20,col,"bold",width=132)
        val=rows[-1]["gold"][i]
        label(d,x+34,184,f"{val:.1f} k" if val is not None else "遮挡",30,col,"num" if val is not None else "bold")
    vals = [v for o in c["readings"] for v in o["gold"] if v is not None]
    lo,hi = math.floor(min(vals)),math.ceil(max(vals))
    hi=max(hi,lo+1)
    left,right,top,bottom=1441,1879,231,349
    a,b = [sec(row["clock"]) for row in (c["readings"][0],c["readings"][-1])]
    px=lambda s: left + (right-left)*(s-a)/max(1,b-a)
    py=lambda v: bottom-(bottom-top)*(v-lo)/(hi-lo)
    for v in (lo,(lo+hi)/2,hi):
        yy=py(v)
        d.line((left,yy,right,yy),fill=LINE,width=1)
        label(d,left-10,yy-7,f"{v:g}",16,FAINT,"num",align="rt")
    for x,s,anchor in [(left,a,"lt"),((left+right)/2,(a+b)//2,"mt"),(right,b,"rt")]:
        label(d,x,363,stamp(s),17,MUTED,"num",align=anchor)
    endx=px(sec(rows[-1]["clock"]))
    line_dash(d,(endx,top),(endx,bottom),GOLD if focus else FAINT,1,2,5)
    for i,col in enumerate(TEAM):
        prev=None
        for idx,row in enumerate(rows):
            v=row["gold"][i]
            if v is None:
                prev=None
                continue
            pt=(px(sec(row["clock"])),py(v))
            if prev:
                if i:
                    line_dash(d,prev,pt,col,width=3)
                else:
                    d.line([prev,pt],fill=col,width=4)
            x,y=pt
            rad=5 if idx==len(rows)-1 else 2
            dot=(x-rad,y-rad,x+rad,y+rad)
            if i:
                d.rectangle(dot,fill=col)
            else:
                d.ellipse(dot,fill=col)
            prev=pt


def map_panel(im,d,c,rows,mini,focus):
    card(d,(1376,408,1903,755))
    row=rows[-1]
    label(d,1394,425,"双方活动区域",26,TEXT,"bold")
    label(d,1883,437,"官播视角  /  固定朝向",16,MUTED,align="rt")
    x,y,side,_=MAP
    base=ImageEnhance.Color(mini[row["t"]]).enhance(.57)
    base=ImageEnhance.Brightness(base).enhance(.77)
    md=ImageDraw.Draw(base)
    prior=[]
    masks=[]
    for i,col in enumerate(TEAM):
        prev=next((o for o in reversed(rows[:-1]) if o["zones"][i]),None)
        prior.append(prev)
        mask=Image.new("L",(side,side))
        maskdraw=ImageDraw.Draw(mask)
        for nx,ny in row["zones"][i]:
            radius=16 if i else 19
            cx,cy=round(nx*(side-1)),round(ny*(side-1))
            maskdraw.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),fill=255)
        masks.append(mask)
        base.paste(Image.new("RGB",base.size,col),mask=mask.point(lambda a:a*0.26))
    overlap=ImageChops.multiply(*masks)
    if overlap.getbbox():
        hatch=base.copy()
        h=ImageDraw.Draw(hatch)
        for offset in range(-side,side*2,9):
            h.line((offset,0,offset-side,side),fill=TEAM[0],width=2)
            h.line((offset+4,0,offset+4-side,side),fill=TEAM[1],width=2)
        base.paste(hatch,mask=overlap)
    md=ImageDraw.Draw(base)
    for i,col in enumerate(TEAM):
        radius=16 if i else 19
        for old in [True,False]:
            ob=prior[i] if old else row
            if ob is None:
                continue
            for nx,ny in ob["zones"][i]:
                cx,cy=round(nx*(side-1)),round(ny*(side-1))
                rect=(cx-radius,cy-radius,cx+radius,cy+radius)
                if old:
                    for a in range(0,360,40):
                        md.arc(rect,start=a,end=a+22,fill=col,width=2)
                else:
                    md.ellipse(rect,outline=col,width=3)
    im.paste(base,(x,y))
    d.rectangle((x-1,y-1,x+side,y+side),outline=GOLD if focus else LINE,width=1)
    for i,col in enumerate(TEAM):
        yy=479+i*122
        d.rounded_rectangle((1648,yy+2,1653,yy+23),radius=2,fill=col)
        label(d,1662,yy,c["teams"][i],21,col,"bold",width=214)
        wrap(d,1649,yy+33,row["landmarks"][i].replace("｜"," · "),233,47,20)
        st=prior[i]["clock"] if prior[i] else "—"
        label(d,1649,yy+85,f"前次  {st}",17,FAINT)
    label(d,1393,728,f"实线  {row['clock']}    ·    虚线  前次确认    ·    交叠区用双色斜纹",15,MUTED,width=490)


def guide(d,c,t,final):
    a=c["analysis"]
    card(d,(1376,768,1903,1031),CARD2)
    roster=latest(c["rosters"],t)
    if roster:
        r=roster[-1]
        label(d,1394,785,"个人经济",26,TEXT,"bold")
        label(d,1884,795,f"最近可见  {r['clock']}  /  金币",17,MUTED,align="rt")
        for i,col in enumerate(TEAM):
            x=1394+i*249
            label(d,x,826,c["teams"][i],19,col,"bold")
            rows=[v for v in r["rows"] if v[0] in (c["teams"][i],i)]
            for j,(_,name,v) in enumerate(rows):
                yy=857+j*32
                label(d,x,yy,name,20,TEXT,width=136)
                label(d,x+228,yy,v,21,col,"num",align="rt")
        return
    label(d,1394,786,"为什么选这个指标" if final else "怎样读这段交手",24,TEXT,"bold")
    reason,steps=(a["reason"],a["steps"]) if final else GUIDES[a["method"]]
    if c["id"]==11 and not final:
        steps="从开场比分起算。击败横幅先到时先记一次，顶栏刷新后核对同一事件。"
    d.line((1394,827,1883,827),fill=LINE)
    label(d,1394,842,"选用依据" if final else "观察问题",17,GOLD,"bold")
    wrap(d,1496,839,reason,386,72,21)
    d.line((1394,916,1883,916),fill=LINE)
    label(d,1394,931,"处理步骤",17,GOLD,"bold")
    wrap(d,1496,926,steps,387,93,21)


def input_pair(rows,key):
    return rows[-1].get(key,[None,None])


def exchange(d,c,rows,kills):
    baseline,k=kills[0]["kills"],kills[-1]["kills"]
    values=[v-b if v is not None and b is not None else None for v,b in zip(k,baseline)]
    confirmed=rows[-1].get("values")
    if isinstance(confirmed,list):
        values=[max(v,m) if v is not None and m is not None else v if m is None else m for v,m in zip(values,confirmed)]
    for i,col in enumerate(TEAM):
        yy=940+i*38
        label(d,34,yy-4,c["teams"][i],20,col,"bold",width=136)
        for j in range(5):
            x=177+j*51
            d.rounded_rectangle((x,yy,x+42,yy+15),radius=4,fill=col if values[i] is not None and j<values[i] else LINE)
        label(d,447,yy-8,"—" if values[i] is None else f"+{values[i]}",25,col,"num")
    label(d,557,927,"区间交换差",17,MUTED)
    if None not in values:
        delta=values[0]-values[1]
        label(d,557,955,"双方持平" if not delta else f"{c['teams'][int(delta<0)]} 多{abs(delta)}次",28,TEXT,"bold",width=207)
    label(d,34,1007,f"每格一次新增击杀  ·  基准 {c['observations'][0]['clock']}",15,FAINT)


def difference(d,c,rows):
    gold=rows[-1]["gold"]
    if None in gold:
        label(d,34,942,"顶栏遮挡，等候双边读数",23,MUTED)
        return
    delta=round(gold[0]-gold[1],1)
    lead=("双方持平" if not delta else f"{c['teams'][int(delta<0)]}领先 {abs(delta):.1f}k")
    label(d,34,927,lead,32,TEXT,"bold")
    cx,left,right,y=397,64,730,986
    d.line((left,y,right,y),fill=LINE,width=9)
    d.line((cx,y-12,cx,y+11),fill=MUTED,width=2)
    if delta:
        target=cx-min(1,max(-1,delta/2))*324
        d.line((cx,y,target,y),fill=TEAM[int(delta<0)],width=9)
        d.ellipse((target-7,y-7,target+7,y+7),fill=TEAM[int(delta<0)])
    label(d,left,1005,f"{c['teams'][0]}  +2.0k",16,TEAM[0])
    label(d,cx,1005,"0",16,FAINT,"num",align="mt")
    label(d,right,1005,f"{c['teams'][1]}  +2.0k",16,TEAM[1],align="rt")


def resources(d,c,rows):
    first=sec(c["analysis_obs"][0]["clock"])
    end=max(first+1,sec(c["analysis_obs"][-1]["clock"]))
    for side,color in enumerate(TEAM):
        left,right=46+side*368,366+side*368
        low,high=988,962
        known=[o for o in rows if isinstance(o.get("values"),list) and o["values"][side] is not None]
        if not known:
            label(d,left,942,"等待计数",22,MUTED)
            continue
        base=known[0]["values"][side]
        cur=known[-1]["values"][side]
        label(d,left,926,f"{c['teams'][side]}   {cur} − {base} = {cur-base} 个",23,color,"bold",width=325)
        for y in (low,high):
            d.line((left,y,right,y),fill=LINE,width=1)
        prev=None
        for row in rows:
            vals=row.get("values")
            v=vals[side] if isinstance(vals,list) else None
            if v is None:
                prev=None
                continue
            xx=left+(sec(row["clock"])-first)/(end-first)*(right-left)
            yy=low-(v-base)*(low-high)
            if prev:
                d.line((prev[0],prev[1],xx,prev[1],xx,yy),fill=color,width=4)
            d.rectangle((xx-3,yy-3,xx+3,yy+3),fill=color)
            prev=(xx,yy)
        label(d,left,1005,c["analysis_obs"][0]["clock"],15,FAINT,"num")
        lead="遮挡 · 上次" if known[-1]["t"]<rows[-1]["t"] else "读数"
        label(d,right,1004,f"{lead} {known[-1]['clock']}",15,MUTED,align="rt")


def survival(d,c,rows):
    o=rows[-1]
    vals=o.get("values") or [None,None]
    for i,col in enumerate(TEAM):
        yy=945+i*38
        label(d,34,yy-10,c["teams"][i],20,col,"bold",width=132)
        for j in range(5):
            x=204+j*48
            alive=vals[i] is not None and j<vals[i]
            d.ellipse((x-4,yy-10,x+4,yy-2),fill=col if alive else LINE)
            d.rounded_rectangle((x-8,yy,x+8,yy+11),radius=4,fill=col if alive else LINE)
            if not alive and vals[i] is not None:
                d.line((x-9,yy+12,x+9,yy-10),fill=FAINT,width=2)
        label(d,478,yy-12,f"{vals[i]} 人" if vals[i] is not None else "待核",24,col,"bold")
    if None not in vals:
        v=vals[0]-vals[1]
        label(d,562,931,"全队存活差",17,MUTED)
        label(d,562,962,"双方持平" if not v else f"{c['teams'][int(v<0)]} 多{abs(v)}人",26,TEXT,"bold",width=194)
    label(d,34,1007,"每个图符代表一名队员   /   划线表示阵亡",15,FAINT)


def stage_compare(d,rows):
    # Keep both confirmed contacts visible after the second contact resolves.
    first=next((o for o in rows if o["stage"]=="草口近战"),None)
    second=next((o for o in rows if o["stage"]=="中塔侧石隙"),None)
    sel=[first,second] if first and second else rows[-2:]
    for j,o in enumerate(sel):
        x=35+j*350
        d.ellipse((x,953,x+14,967),outline=GOLD,width=3,fill=GOLD if j==len(sel)-1 else CARD)
        label(d,x+25,936,o["clock"],20,GOLD,"num")
        wrap(d,x+25,964,o.get("stage") or o["result"],300,53,24,face="bold")
    if len(sel)>1:
        d.line((218,948,361,948),fill=LINE,width=3)
        d.polygon([(360,944),(369,948),(360,952)],fill=FAINT)


def co_location(d,rows):
    o=rows[-1]
    for i,(title,key) in enumerate([("进攻队员","actors"),("进攻兵线","minions")]):
        x=34+i*352
        d.rounded_rectangle((x,929,x+333,1006),radius=7,fill=CARD2)
        label(d,x+13,939,title,16,GOLD)
        wrap(d,x+13,964,o.get(key) or "待确认",304,34,23,face="bold")


def timeline(d,rows):
    points=rows[-3:]
    n=len(points)
    for j,o in enumerate(points):
        x=45+j*244
        if j:
            d.line((x-219,951,x,951),fill=LINE,width=3)
            interval=sec(o["clock"])-sec(points[j-1]["clock"])
            label(d,x-(122 if interval==0 else 106),928,"同一局内秒" if interval==0 else f"+{interval} 秒",16,MUTED)
        d.ellipse((x-6,945,x+6,957),fill=GOLD if j==n-1 else FAINT)
        label(d,x,968,o["clock"],19,GOLD,"num")
        label(d,x,994,o.get("stage") or o["result"],20,TEXT,"bold",width=211)


def method(d,c,rows,readings,kills):
    card(d,(16,864,781,1031))
    title=c["analysis"]["method"]
    d.rounded_rectangle((33,881,39,907),radius=2,fill=GOLD)
    label(d,50,880,title,24,TEXT,"bold",width=659)
    d.line((34,917,762,917),fill=LINE)
    if title=="区间新增击杀与交换差":
        exchange(d,c,rows,kills)
    elif title=="团队经济差":
        difference(d,c,readings)
    elif title=="两次交锋的地标变化":
        stage_compare(d,rows)
    elif title=="同一地点可见的己方队员与兵线":
        co_location(d,rows)
    elif title=="同队中立资源计数增量":
        resources(d,c,rows)
    elif title=="全队存活人数差":
        survival(d,c,rows)
    elif title=="推进阶段及相邻画面证据间隔":
        timeline(d,rows)
    else:
        raise ValueError(f"Unsupported official method: {title}")


def terminal(d,c):
    card(d,(1376,96,1903,755),CARD2)
    label(d,1400,136,"镜头状态",20,GOLD,"bold")
    label(d,1400,198,"水晶终局动画",39,TEXT,"bold")
    d.line((1400,264,1882,264),fill=LINE)
    wrap(d,1400,300,"官播切入终局镜头，场上读数在这里停止。",457,130,27)
    label(d,1400,516,"末次场上定位",18,MUTED)
    prev=next(o for o in reversed(c["maps"]) if o["t"]<ANIMATION and any(o["zones"]))
    label(d,1400,558,prev["clock"],48,GOLD,"num")
    label(d,1400,629,"水晶平台与泉水入口",25,TEXT,"bold")


def draw(c,t,mini,final,animation,phase_t=None,evidence_pts=None):
    im=Image.new("RGB",(1920,1080),BG)
    d=ImageDraw.Draw(im)
    a=c["analysis"]
    rows=latest(c["analysis_obs"],t)
    gold=latest(c["readings"],t)
    kills=latest(c["kills"],t)
    maps=latest(c["maps"],t)
    if not all([rows,gold,kills,maps]):
        raise ValueError("Missing opening data")
    current=rows[-1]
    phase_t=t if phase_t is None else phase_t
    focus=t>=a["turning_t"]-1e-7 and phase_t<a["turning_t"]+1.8 and not final
    clock=max([current,gold[-1],kills[-1],maps[-1],*latest(c["rosters"],t)],key=lambda o:o["t"])["clock"]
    d.rectangle((16,14,21,78),fill=GOLD)
    if final and c["rosters"]:
        label(d,36,15,"选用依据",17,GOLD,"bold")
        wrap(d,125,11,a["reason"],1222,31,22)
        label(d,36,54,"处理步骤",17,GOLD,"bold")
        wrap(d,125,48,a["steps"],1222,37,22)
    else:
        label(d,36,13,f"KPL  /  团战观察     {int(c['id']):02d}      ·      "+ "   ×   ".join(c["teams"]),20,GOLD,"bold",width=1264)
        label(d,34,44,a["question"],38,TEXT,"bold",width=1312)
    d.line((1376,16,1376,75),fill=LINE,width=2)
    label(d,1395,15,SIGNATURE,26,TEXT,"num")
    phase="证据定格" if final else "关键转折" if focus else "官播实况"
    d.ellipse((1397,59,1407,69),fill=GOLD if final or focus else TEAM[0])
    label(d,1419,51,phase,18,GOLD if focus or final else MUTED)
    label(d,1886,50,"最近取证  "+clock,20,MUTED,align="rt")
    if animation:
        terminal(d,c)
    else:
        economy(d,c,gold,focus)
        map_panel(im,d,c,maps,mini,focus)
    guide(d,c,t,final)
    method(d,c,rows,gold,kills)
    card(d,(794,864,1359,1031),"#2F2A25" if focus else CARD2)
    d.rounded_rectangle((812,883,819,902),radius=3,fill=GOLD if focus or final else FAINT)
    label(d,829,880,"复盘结论" if final else "转折判断" if focus else "现场观察",19,GOLD if focus or final else MUTED,"bold")
    label(d,1341,880,current["clock"],22,GOLD,"num",align="rt")
    wrap(d,813,915,a["conclusion"] if final else current["note"],525,105,25,face="bold")
    d.line((16,1041,1903,1041),fill=LINE)
    label(d,17,1052,"素材   "+c["source"],17,FAINT,width=855)
    label(d,967,1052,"官播原声  ·  恢复局内原速" if not final else "末帧定格  ·  原声同步停",17,MUTED)
    label(d,1901,1052,f"最近证据源帧   {(t if evidence_pts is None else evidence_pts):.3f} s",17,FAINT,align="rt")
    return im,dict(latest_gold_t=gold[-1]["t"] if not animation else None,latest_map_t=maps[-1]["t"] if not animation else None,
                   latest_analysis_t=current["t"],latest_kills_t=kills[-1]["t"] if not animation else None)


def prepare(c):
    n=c["id"]
    folder=RUN/"layers"/f"{n:02d}"
    folder.mkdir(parents=True,exist_ok=True)
    start,end,speed=c["start"],c["end"],c.get("speed",2)
    sources={start,end,*(o["t"] for k in ("readings","maps","rosters","analysis_obs","kills") for o in c[k])}
    if n==9:
        sources.add(ANIMATION)
    pts=source_times(n)
    final_frame=round((end-start)*speed*25)
    times={}
    for s in sorted(sources):
        if start<=s<=end:
            # Input seeking returns a VFR frame at or after the requested source second.
            # The game is decoded with its PTS offset from nominal start preserved.
            actual_pts=at_or_after(pts,s)
            frame=min(final_frame,math.ceil((actual_pts-start)*speed*25-1e-7))
            if s==start:
                frame=0
            elif s==end:
                frame=final_frame
            times[frame]=s
    if start<=c["analysis"]["turning_t"]+1.8<end:
        release=math.ceil((c["analysis"]["turning_t"]+1.8-start)*speed*25-1e-7)
        if release not in times:
            times[release]=max(s for f,s in times.items() if f<release)
    times=dict(sorted(times.items()))
    mini={}
    for row in c["maps"]:
        if n==9 and row["t"]>=ANIMATION:
            continue
        mpath=folder/f"map_{row['t']:.6f}.png"
        if not mpath.exists():
            extract(c,row["t"],"scale=1280:720,crop=226:226:0:0,scale=238:238:flags=lanczos").save(mpath)
        mini[row["t"]]=Image.open(mpath).convert("RGB")
    manifest=[]
    concat=["ffconcat version 1.0"]
    for ix,(frame,s) in enumerate(times.items()):
        actual=start+frame/(speed*25)
        final=s==end
        animation=n==9 and s>=ANIMATION
        actual_pts=at_or_after(pts,s)
        im,meta=draw(c,s,mini,final,animation,actual,actual_pts)
        fn=f"panel_{frame:05d}.png"
        if final:
            im.paste(extract(c,end,"scale=1344:756:flags=lanczos"),(16,96))
        im.save(folder/fn,compress_level=2)
        until=list(times)[ix+1] if ix+1<len(times) else frame+150
        concat.extend([f"file {fn}",f"duration {(until-frame)/25:.6f}"])
        for key in tuple(meta):
            meta[key.replace("_t","_pts")]=at_or_after(pts,meta[key]) if meta[key] is not None else None
        manifest.append(dict(frame=frame,source_t=s,source_pts=actual_pts,output_t=frame/25,is_hold=final,is_animation=animation,png=fn,**meta))
    concat.append(f"file {fn}")
    (folder/"panels.ffconcat").write_text("\n".join(concat)+"\n",encoding="ascii")
    write(folder/"manifest.json",manifest)
    return folder,manifest


def render(n,prepare_only=False):
    c=load_data(n)
    folder,events=prepare(c)
    if prepare_only:
        return
    start,end,speed=c["start"],c["end"],c.get("speed",2)
    duration=(end-start)*speed
    total=duration+6
    dest=DEST/(f"{n:02d}_Codex-GPT-6.2-Astra-Ultra_"+re.sub(r'[<>:"/\\|?*]','',c["title"])+".mp4")
    dest.parent.mkdir(parents=True,exist_ok=True)
    temp=folder/"export.mp4"
    audio=next((WORK/"archive_4b").glob(f"{n:02d}_*.mp4"))
    filt=(f"[0:v]trim=end={end-start:.6f},setpts={speed}*PTS,fps=fps=25:start_time=0:round=up,scale=1344:756:flags=lanczos,setsar=1,tpad=stop_mode=clone:stop_duration=7[game];"
          f"[1:v]fps=25,format=yuv420p[base];[base][game]overlay=16:96:enable='lt(t,{duration:.6f})',format=yuv420p[v]")
    cmd=[FF,"-y","-hide_banner","-loglevel","error","-ss",str(start),"-threads","3","-i",str(ROOT/"比赛回放选材"/c["source"]),
         "-f","concat","-safe","0","-i",str(folder/"panels.ffconcat"),"-i",str(audio),"-filter_complex_threads","3","-filter_complex",filt,
         "-map","[v]","-map","2:a:0","-t",f"{total:.6f}","-c:v","libx264","-preset","veryfast","-crf","18","-threads","5",
         "-c:a","copy","-metadata",f"artist={SIGNATURE}","-metadata",f"title={c['analysis']['title']} | {SIGNATURE}","-movflags","+faststart",str(temp)]
    subprocess.run(cmd,check=True)
    temp.replace(dest)
    write(RUN/"media"/f"{n:02d}.json",dict(id=n,filename=dest.name,source=c["source"],source_start=start,source_end=end,speed=speed,
         frames=events[-1]["frame"]+150,hold_frames=150,game_rect=GAME,map_rect=MAP,signature=SIGNATURE,source_audio=audio.name,
         evidence_timing="ceil((source_PTS - nominal_cut_start) * 2 * 25), first frame and fixed end hold clamped",
         analysis_sha256=hashlib.sha256((RUN/f"analysis/{n:02d}.json").read_bytes()).hexdigest(),
         manifest_sha256=hashlib.sha256((folder/"manifest.json").read_bytes()).hexdigest(),
         sha256=hashlib.file_digest(dest.open("rb"),"sha256").hexdigest(),manifest=str((folder/"manifest.json").relative_to(ROOT))))
    print(f"{n:02d}  {total:.2f} s  {dest.name}",flush=True)


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("ids",nargs="+",type=int)
    cli.add_argument("--prepare",action="store_true")
    args=cli.parse_args()
    for n in args.ids:
        render(n,args.prepare)
