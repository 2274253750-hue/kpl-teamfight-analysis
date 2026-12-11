"""Assemble the plain-text experimental record from the actual run and QA receipts."""
import datetime
import json
import re
from pathlib import Path
from render_cases import ROOT,WORK,DEST
from update_label_records import ARCHIVE, save_section

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def fmt(v):
    return "遮挡" if v is None else f"{v:.1f}k"

def pair(v):
    return " / ".join(str(a) for a in v)

def short(value):
    return str(value).replace("；","，").replace(";","，")

def main():
    cases=[]
    for i in range(1,14):
        k=f"{i:02d}"
        c=read(WORK/f"cases/{k}.json")
        qa=read(WORK/f"qa/{k}.check.json")
        md=read(WORK/f"qa/{k}.media.json")
        mod=read(WORK/f"model/{k}.json")
        rev=read(WORK/f"model/{k}.review.json")
        extra=read(WORK/f"econ/{k}.json")
        if qa.get("sha256"): assert qa["sha256"]==md["sha256"],k
        assert md["decoded"] and md["bytes"]==(ROOT/ARCHIVE/md["file"]).stat().st_size,k
        cases.append((k,c,qa,md,mod,rev,extra))
    total=sum(item[3]["duration"] for item in cases)
    obs_count=sum(len(item[1]["observations"]) for item in cases)
    all_reads=sum(len({o["t"] for o in item[1]["observations"]+item[6]}) for item in cases)
    source_count=len({x[1]["source"] for x in cases})
    now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    out=[
        "KPL 官播关键团战可视化分析｜实验记录",
        f"2026年11月22日  ·  最终核验 {now}（北京时间）",
        "",
        "一　交付与读法",
        f"从本地{source_count}个回放文件选出13段交手。成片合计{int(total)//60}分{total%60:.1f}秒（含每片末尾6秒定格），见同目录《可视化分析结果》。",
        f"共记录{obs_count}个有地标和局势说明的观测点。加入补采后，经济栏覆盖{all_reads}个不同源时点。每段独立采用简表中的一种方法。",
        "观众按熟悉王者峡谷基本地标的赛事观众设定。成片为1920×1080、25帧/秒、H.264视频和AAC原声。全片按局内时钟还原速度。",
        "主画面保留官播HUD。右上为蓝、红双方总经济（1k＝1000金币），实线圆点与虚线方点使用同一纵轴。图旁读数保留顶栏0.1k精度。缺数时显示遮挡并断线。",
        "右中小地图保持原播朝向，蓝方基地在左下、红方基地在右上。实线圈标记本次可确认的局部活动区，虚线还原上一定位。两队分开记录，标注不表示整队均已到场。",
        "左下给出所选方法和阶段性结果。右下在有个人榜时逐队列出最近榜单，其余时间显示最近的交手进程。片尾定格同时列出选用依据、处理步骤及复核结论。",
        "局内时钟读取自官播顶栏，源秒从各素材文件开头计。表内PTS是FFmpeg按该源秒解出的首帧显示时间。成片秒按（源秒－片首源秒）×2计算，图层向上对齐到首个可用的25 fps输出帧。个别原片是可变帧率，同一局内秒可能有多次刷新。",
        "",
        "二　实验进程",
        "15:03–15:06　盘点8个本地MP4，读取《KPL官播关键团战可视化制作提示词》及配套指标简表。核查屏幕旋转、回放速度、音轨、导播遮挡及局内时钟。三段已裁短录像和G4至G7的连续实况足以选材。",
        "15:05起　从候选素材抽取团前、交手及团后原帧。读取总经济、击杀、位置和目标提示。个人榜另按姓名、队伍、原值登记。视野切换时根据官播显示撤下失去证据的位置。",
        "15:06起　通过 local-harness 的 OpenAIProvider.complete 连接本机 Ollama（127.0.0.1:11434/v1），调用 qwen3-vl:4b-instruct-q4_K_M。每例传入三张带源时码的原片截图拼图、用户的制作提示词与指标简表、该段观测记录。模型输出方法校核、证据、字幕和限制。",
        "首轮无观测表的探索会把塔的状态判断错。正式推理使用源帧和直接读数复核模型回答，并将符合原帧的字幕纳入成片。01、02、04在顶栏刷新点补采后再次推理。各段的原答和最终编辑决定见后文。",
        f"13次最终采用的模型调用耗时合计{sum(item[4]['duration_s'] for item in cases):.2f}秒，探索及被替代的旧轮另存。原始请求、模型ID、响应、输入帧摘要与调用起止时间保存在 _work/model。",
        "15:07起　制作首段试片，确认官播主画面、经济双线、关键帧方法结果和活动区可同时辨认。原片均为约2倍速，视频时间戳放慢2倍，原声音频以0.5倍速校正。末帧停留6秒供静音复算，原声在该处结束。",
        "15:10起　加密读取转折点之间的经济和比分。对01、02、04逐帧核对同一局内秒内的顶栏刷新。对07、08区分计数和横幅的更新时间，对09定位收起小地图的第一帧。",
        "15:14起　逐片导出、关闭音轨查看转折及末帧，对照源画面复算所选方法。对07补回红方最近可见的虚线轮廓，对08前移资源计数提示，对09前移减员时点并在终局切换时收起场上数据。",
        "技术验收对最终文件逐一解码视频和音频，核对时长、帧数、编码、分辨率及 SHA-256。原始观测、补采、模型响应和核验文件分别位于 _work/cases、_work/econ、_work/model、_work/qa。",
        "",
        "三　成片索引",
    ]
    for k,c,qa,md,mod,rev,extra in cases:
        out.append(f"{k}　{md['file']}　｜　{c['observations'][0]['clock']}–{c['observations'][-1]['clock']}　｜　{md['duration']:.1f}秒　｜　{c['method']}")
    out+=["","四　逐片观测与验收","以下双方数字均按该片蓝方／红方顺序排列。场上位置采用官播可见范围，队内实际获得的视野以有明确视野提示的帧为限，其余记为未知。"]
    for k,c,qa,md,mod,rev,extra in cases:
        pts=md["source_frames"]
        def frame(t):
            return f"{pts[str(t)]['seconds']:.6f}" if str(t) in pts else f"{next(v['seconds'] for key,v in pts.items() if float(key)==t):.6f}"
        out+=["","─"*48,f"{k}　{c['title']}",f"来源　比赛回放选材/{c['source']}　｜　原片 {c['start']}–{c['end']} 秒　｜　官播连续实况",
            f"队伍　蓝 {c['teams'][0]}　／　红 {c['teams'][1]}",f"片段问题　{c['question']}",
            f"简表方法　{c['method']}",f"选用依据　{short(c['reason'])}",f"处理步骤　{short(c['steps'])}",
            f"复核结论　{rev['caption']}",
            f"本地推理　{mod['started'][11:19]}–{mod['finished'][11:19]}，输入原片秒 {', '.join(str(f['source_seconds']) for f in mod['frames'])}。模型原字幕「{(mod.get('structured') or {}).get('caption','见原始应答')}」",
            f"编辑记录　{rev['decision']}",
            "阶段观测　局内钟／源帧PTS秒／成片秒　｜　团队经济　｜　顶栏击杀　｜　蓝方／红方可见地标　｜　方法结果与现场",
        ]
        for o in c["observations"]:
            econ=pair(map(fmt,o["gold"]))
            et=(o["t"]-c["start"])*c["speed"]
            out.append(f"  {o['clock']}／{frame(o['t'])}／{et:.2f}　｜　{econ}　｜　{pair(o['kills'])}　｜　{pair(o['landmarks'])}　｜　{short(o['result'])}。{o['note']}")
        if extra:
            out.append("经济与比分补采　局内钟／源帧PTS秒　｜　双方总经济　｜　双方击杀")
            for o in extra:
                out.append(f"  {o['clock']}／{frame(o['t'])}　｜　{pair(map(fmt,o['gold']))}　｜　{pair(o['kills'])}")
        if c["rosters"]:
            for r in c["rosters"]:
                out.append(f"个人经济榜　{r['clock']}，原帧PTS {frame(r['t'])}秒，成片 {(r['t']-c['start'])*2:.2f}秒。原榜单位为金币。")
                for team in c["teams"]:
                    out.append("  "+team+"　"+"　".join(f"{name} {v}" for tm,name,v in r["rows"] if tm==team))
        else:out.append("个人经济　所选窗口内未见可辨个人经济榜。")
        out.append("静音回查　经济图在右上，个人榜在右下，方法结果在左下，小地图在右中。以下各项成片时码均由导出MP4解码后读取。")
        for a in qa.get("checks",[]):
            out.append(f"  成片 {a.get('export_sec','见校验文件')}秒　｜　源 {a.get('t','')}秒　｜　局内 {a.get('clock','')}　｜　经济 {a.get('economic','')}　｜　方法 {a.get('method','')}　｜　地图 {a.get('map','')}")
        if not qa.get("checks"):
            out.append("  "+json.dumps(qa,ensure_ascii=False))
        out+= [f"导出验证　{md['file']}　｜　{md['duration']:.2f}秒，{md['frames']}帧　｜　{md['video']}，AAC 48 kHz　｜　音画全程解码通过",f"SHA-256　{md['sha256']}"]
    data="\n".join(out)+"\n"
    save_section("4B",data)
    print(len(data),total,obs_count,all_reads)

if __name__=="__main__":main()
