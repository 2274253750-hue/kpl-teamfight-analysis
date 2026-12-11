"""Draw broadcast-aligned evidence panels and mux real-time KPL sequences."""
import argparse
import io
import json
import math
import re
import subprocess
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WORK = Path(__file__).resolve().parent
ROOT = WORK.parent
FF = str(next((WORK / "btools/imageio_ffmpeg/binaries").glob("ffmpeg*.exe")))
DEST = ROOT / "可视化分析结果"
BG = "#101921"
CARD = "#1a2934"
EDGE = "#40525e"
WHITE = "#edf4f4"
SOFT = "#b6c6cd"
BLUE, RED = "#65c9ff", "#ff998d"
ACCENT = "#dfc38e"


@lru_cache(maxsize=None)
def font(size, style="normal"):
    name = {"normal":"msyh.ttc", "bold":"msyhbd.ttc", "mono":"consola.ttf"}[style]
    return ImageFont.truetype("C:/Windows/Fonts/" + name, size)


def label(d, xy, value, size=23, color=WHITE, style="normal", width=None):
    value = str(value)
    while width and d.textlength(value,font=font(size,style)) > width and size > 15:
        size -= 1
    d.text(xy, value, fill=color, font=font(size,style), anchor="lt")


def lines(d, xy, value, size, width, color=WHITE, max_lines=3, style="normal"):
    value = str(value)
    while size >= 15:
        rows, row = [], ""
        for ch in value:
            if row and (d.textlength(row+ch,font=font(size,style))>width or ch=="\n"):
                rows.append(row)
                row = ""
            if ch!="\n":
                row += ch
        if row:
            rows.append(row)
        if len(rows)<=max_lines or size==15: break
        size-=1
    for i,row in enumerate(rows):
        label(d,(xy[0],xy[1]+i*(size+7)),row,size,color,style)


def sec(clock):
    parts = re.findall(r"\d+",str(clock))
    return int(parts[0])*60+int(parts[1])


def stamp(seconds):
    return f"{int(seconds)//60:02d}:{int(seconds)%60:02d}"


def game_crop(c):
    if c.get("crop"):
        return "crop=" + ":".join(str(a) for a in c["crop"]) + ","
    return "crop=1280:720:145:0," if c["source"].startswith("Record") else ""


def area_img(c, obs):
    src=ROOT/"比赛回放选材"/c["source"]
    filt=game_crop(c)+"scale=1280:720,crop=226:226:0:0,scale=238:238"
    data=subprocess.check_output([FF,"-loglevel","error","-ss",str(obs["t"]),"-i",str(src),"-frames:v","1","-vf",filt,"-f","image2pipe","-c:v","png","-"])
    return Image.open(io.BytesIO(data)).convert("RGB")


def econ(d,c,visible):
    d.rounded_rectangle((1392,104,1896,388),14,fill=CARD)
    label(d,(1416,122),"团队总经济",29,style="bold")
    label(d,(1658,132),(visible[-1]["clock"] if visible else "—")+"   /   单位  k 金币",18,SOFT)
    for i,(team,col) in enumerate(zip(c["teams"],[BLUE,RED])):
        x=1418+i*234
        d.line((x,188,x+23,188),fill=col,width=4)
        if i: d.rectangle((x+9,184,x+15,192),fill=col)
        else: d.ellipse((x+9,184,x+16,192),fill=col)
        label(d,(x+31,176),team,19,col,width=130)
        val=visible[-1]["gold"][i] if visible else None
        if isinstance(val,(int,float)):
            label(d,(x+151,174),f"{val:.1f}k",21,col,"mono")
        else: label(d,(x+151,174),"遮挡" if visible else "待取",20,col)
    observations=c["economic"]
    vals=[v for o in observations for v in o["gold"] if isinstance(v,(int,float))]
    lo=math.floor(min(vals)) if vals else 0
    hi=max(lo+1,math.ceil(max(vals))) if vals else 1
    a,b=sec(observations[0]["clock"]),sec(observations[-1]["clock"])
    px=lambda s:1470+(s-a)/max(1,b-a)*388
    py=lambda v:336-(v-lo)/max(1,hi-lo)*117
    for v in (lo,(lo+hi)/2,hi):
        y=py(v)
        d.line((1470,y,1858,y),fill=EDGE,width=1)
        label(d,(1417,y-7),f"{v:g}",16,SOFT,"mono")
    for i,col in enumerate([BLUE,RED]):
        prev=None
        for ob in visible:
            value=ob["gold"][i]
            if not isinstance(value,(int,float)):
                prev=None
                continue
            pt=(px(sec(ob["clock"])),py(value))
            if prev:
                if i:
                    dist=math.dist(prev,pt)
                    for off in range(0,math.ceil(dist),11):
                        seg=lambda a:tuple(prev[k]+(pt[k]-prev[k])*min(1,a/max(dist,1)) for k in [0,1])
                        d.line([seg(off),seg(off+7)],fill=col,width=3)
                else: d.line([prev,pt],fill=col,width=4)
            x,y=pt
            (d.rectangle if i else d.ellipse)((x-4,y-4,x+4,y+4), fill=col)
            prev=pt
    for p,s in [(1470,a),(1652,(a+b)//2),(1834,b)]:
        label(d,(p-16,350),stamp(s),17,SOFT,"mono")


def map_panel(im,d,c,visible,mini):
    d.rounded_rectangle((1392,402,1896,748),14,fill=CARD)
    label(d,(1416,421),"双方活动区域",29,style="bold")
    label(d,(1697,430),"官播小地图朝向",18,SOFT)
    x,y,side=1418,475,238
    d.rectangle((x-1,y-1,x+side,y+side),outline=EDGE)
    if visible:
        ob=visible[-1]
        im.paste(Image.blend(mini[ob["t"]],Image.new("RGB",(side,side),"#101b23"),.46),(x,y))
        prior=[next((z for z in reversed(visible[:-1]) if z["zones"][i]),None) for i in (0,1)]
        for phase in [-2,-1]:
            for i,col in enumerate([BLUE,RED]):
                source=prior[i] if phase==-2 else ob
                if source is None: continue
                for nx,ny in source.get("zones",[[],[]])[i]:
                    cx=min(x+side-12,max(x+12,x+nx*side))
                    cy=min(y+side-12,max(y+12,y+ny*side))
                    radius=15 if i else 19
                    rect=(cx-radius,cy-radius,cx+radius,cy+radius)
                    if phase==-2:
                        for start in range(0,360,45):
                            d.arc(rect,start,start+23,fill=col,width=2)
                    else:
                        rgba=Image.new("RGBA",(2*radius+1,2*radius+1))
                        rd=ImageDraw.Draw(rgba)
                        rgb=tuple(bytes.fromhex(col[1:]))
                        rd.ellipse((1,1,2*radius-1,2*radius-1),fill=(*rgb,65),outline=(*rgb,255),width=3)
                        im.paste(rgba,(round(cx-radius),round(cy-radius)),rgba)
        for i,col in enumerate([BLUE,RED]):
            yy=480+i*101
            label(d,(1677,yy),c["teams"][i],21,col,"bold",width=199)
            lines(d,(1677,yy+34),ob["landmarks"][i],19,196,WHITE,2)
        prev=[z["clock"] if z else "—" for z in prior]
        old=prev[0] if prev[0]==prev[1] else f"蓝 {prev[0]}  红 {prev[1]}"
        label(d,(1418,721),f"实线 {ob['clock']}   /   虚线 {old}    局部可见范围",15,SOFT,width=445)
    else: label(d,(1450,575),"等候首帧定位",20,SOFT)


def roster(d,c,t):
    d.rounded_rectangle((1392,762,1896,1056),14,fill=CARD)
    seen=[r for r in c.get("rosters",[]) if r["t"]<=t+1e-6]
    if not seen:
        label(d,(1417,781),"交手进程",27,style="bold")
        points=[o for o in c["observations"] if o["t"]<=t+1e-6][-2:]
        for idx,o in enumerate(points):
            yy=846+idx*70
            label(d,(1417,yy),o["clock"],20,ACCENT,"mono")
            lines(d,(1496,yy-2),o["result"],20,367,WHITE,2)
        d.line((1417,998,1870,998),fill=EDGE)
        label(d,(1417,1014),"个人经济   /   尚无可核对的个人榜读数",17,SOFT,width=450)
        return
    label(d,(1417,781),"个人经济",27,style="bold")
    r=seen[-1]
    label(d,(1590,790),"最近可见   "+r["clock"],20,ACCENT)
    for i,col in enumerate([BLUE,RED]):
        x=1417+i*235
        label(d,(x,832),c["teams"][i],19,col,"bold")
        rows=[row for row in r["rows"] if row[0] in (c["teams"][i],i)]
        for j,(_,name,v) in enumerate(rows[:5]):
            yy=870+32*j
            label(d,(x,yy),name,18,WHITE,width=140)
            label(d,(x+142,yy),v,19,col,width=69)


def panel(c,t,mini,final=False):
    im=Image.new("RGB",(1920,1080),BG)
    d=ImageDraw.Draw(im)
    visible=[o for o in c["observations"] if o["t"]<=t+1e-6]
    readings=[o for o in c["economic"] if o["t"]<=t+1e-6]
    d.rectangle((24,22,31,82),fill=ACCENT)
    label(d,(53,22),f"KPL   /   团战复盘    {int(c['id']):02d}",19,ACCENT,"bold")
    label(d,(51,52),c.get("neutral_title",c["title"]),34,WHITE,"bold",width=701)
    if final:
        label(d,(764,15),"选用依据",17,ACCENT,"bold")
        lines(d,(856,12),c["reason"],17,508,SOFT,2)
        label(d,(764,59),"处理步骤",17,ACCENT,"bold")
        lines(d,(856,55),c["steps"],17,508,SOFT,2)
    label(d,(1396,24),"  ×  ".join(c["teams"]),26,WHITE,"bold",width=490)
    label(d,(1396,65),("末帧定格  " if final else "最近观测  ")+(visible[-1]["clock"] if visible else "等候首帧"),18,SOFT)
    d.rectangle((23,103,1370,862),fill=EDGE)
    if t>=c.get("animation_start",float("inf")):
        d.rounded_rectangle((1392,104,1896,1056),14,fill=CARD)
        label(d,(1420,144),"水晶终局动画",30,style="bold")
        label(d,(1420,215),"官播已收起场上小地图。",23,SOFT)
        label(d,(1420,320),"最后定位",18,ACCENT)
        label(d,(1420,369),"16:23  ·  水晶平台与泉水口",24)
    else:
        econ(d,c,readings)
        map_panel(im,d,c,visible,mini)
        roster(d,c,t)
    d.rounded_rectangle((24,878,1370,1056),14,fill=CARD)
    label(d,(49,899),c["method"],25,ACCENT,"bold",width=620)
    result=visible[-1].get("result","基准观测") if visible else "等待基准观测"
    if readings:
        sample,first=readings[-1],readings[0]
        if c["method"]=="区间新增击杀与交换差" and None not in sample["kills"]:
            counts=[x-y for x,y in zip(sample["kills"],first["kills"])]
            left=1 if c["id"]==10 else 0
            margin=counts[left]-counts[1-left]
            who=c["teams"][left]
            result=f"{c['teams'][0]} +{counts[0]}    {c['teams'][1]} +{counts[1]}    {who}交换差 {margin:+d}".replace("差 +0","差 0")
            cap=max(1,max(v-i for o in c["economic"] for v,i in zip(o["kills"],first["kills"]) if isinstance(v,int)))
            for k,col in enumerate([BLUE,RED]):
                x=50+k*357
                d.line((x,987,x+308,987),fill=EDGE,width=6)
                if counts[k]>0: d.line((x,987,x+308*counts[k]/cap,987),fill=col,width=6)
        if c["method"]=="团队经济差" and None not in sample["gold"]:
            delta=round(sample["gold"][0]-sample["gold"][1],1)
            result=f"{sample['clock']}   "+(f"{c['teams'][0 if delta>0 else 1]}领先 {abs(delta):.1f}k" if delta else "双方经济持平")
            cap=max(1,max(abs(a-b) for o in c["economic"] for a,b in [o["gold"]] if a is not None and b is not None))
            d.line((50,987,741,987),fill=EDGE,width=3)
            d.line((396,980,396,994),fill=WHITE,width=2)
            d.line((396,987,396-340*delta/cap,987),fill=BLUE if delta>0 else RED,width=7)
    label(d,(49,944),result,30,WHITE,"bold",width=735)
    label(d,(50,1011),c.get("neutral_question",c["question"]),19,SOFT,width=725)
    d.line((805,902,805,1032),fill=EDGE,width=2)
    if visible:
        label(d,(829,899),("复核结论" if final else "画面判断")+"   /   "+visible[-1]["clock"],18,ACCENT)
        lines(d,(829,939),c["review"]["caption"] if final else visible[-1]["note"],24,508,WHITE,3)
    return im


def render(c):
    num=f"{int(c['id']):02d}"
    folder=WORK/"render"/num
    folder.mkdir(parents=True,exist_ok=True)
    src=ROOT/"比赛回放选材"/c["source"]
    c["observations"].sort(key=lambda o:o["t"])
    mini={o["t"]:area_img(c,o) for o in c["observations"]}
    speed=c.get("speed",2)
    duration=(c["end"]-c["start"])*speed
    hold=6
    events=sorted({c["start"],c["end"],c.get("animation_start",c["end"]),*(o["t"] for o in c["economic"]),*(r["t"] for r in c.get("rosters",[]))})
    event_frames={math.ceil((t-c["start"])*speed*25-1e-7):t for t in events if c["start"]<=t<=c["end"]}
    ticks=list(event_frames)
    events=list(event_frames.values())
    manifest=["ffconcat version 1.0"]
    for idx,t in enumerate(events):
        fn=f"panel{idx:03d}.png"
        final=t==c["end"]
        frame=panel(c,t,mini,final)
        if final:
            cmd=[FF,"-loglevel","error","-ss",str(t),"-i",str(src),"-frames:v","1","-vf",game_crop(c)+"scale=1344:756","-f","image2pipe","-c:v","png","-"]
            frame.paste(Image.open(io.BytesIO(subprocess.check_output(cmd))),(25,105))
        frame.save(folder/fn)
        end_tick=ticks[idx+1] if idx+1<len(ticks) else ticks[-1]+hold*25
        manifest.extend([f"file {fn}",f"duration {(end_tick-ticks[idx])/25:.6f}"])
    manifest.append(f"file {fn}")
    (folder/"panels.ffconcat").write_text("\n".join(manifest)+"\n",encoding="ascii")
    filename=num+"_"+re.sub(r'[<>:"/\\|?*]','',c["title"])+".mp4"
    dest=DEST/filename
    tmp=folder/"export.mp4"
    filt=(f"[0:v]trim=duration={duration/speed:.6f},setpts={speed}*(PTS-STARTPTS),{game_crop(c)}scale=1344:756:flags=lanczos,setsar=1,fps=25,tpad=stop_mode=clone:stop_duration={hold+0.3}[game];"
          f"[1:v]fps=25,format=yuv420p[base];[base][game]overlay=25:105:enable='lt(t,{duration:.6f})',format=yuv420p[v];"
          f"[0:a]atrim=duration={duration/speed:.6f},asetpts=PTS-STARTPTS,atempo={1/speed:.8f},apad[a]")
    cmd=[FF,"-y","-hide_banner","-loglevel","error","-ss",str(c["start"]),"-i",str(src),"-f","concat","-safe","0","-i",str(folder/"panels.ffconcat"),"-filter_complex_threads","3","-filter_complex",filt,"-map","[v]","-map","[a]","-t",f"{duration+hold:.3f}","-c:v","libx264","-threads","6","-preset","veryfast","-crf","18","-c:a","aac","-b:a","160k","-movflags","+faststart",str(tmp)]
    subprocess.run(cmd,check=True)
    tmp.replace(dest)
    print(num,filename,round(duration+hold,2),flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("ids",nargs="+",type=int)
    opts=parser.parse_args()
    for case_id in opts.ids:
        data=json.loads((WORK/f"cases/{case_id:02d}.json").read_text(encoding="utf-8-sig"))
        data["review"]=json.loads((WORK/f"model/{case_id:02d}.review.json").read_text(encoding="utf-8-sig"))
        extra=WORK/f"econ/{case_id:02d}.json"
        data["economic"]=sorted(data["observations"]+(json.loads(extra.read_text(encoding="utf-8-sig")) if extra.exists() else []),key=lambda o:o["t"])
        if case_id==9: data["animation_start"]=504.314167
        if (WORK/"titles.json").exists():
            data["neutral_title"],data["neutral_question"]=json.loads((WORK/"titles.json").read_text(encoding="utf-8-sig"))[str(case_id)]
        render(data)
