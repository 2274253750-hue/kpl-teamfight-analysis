"""Maintain the third chapter in the shared experiment log."""
import datetime
import hashlib
import json
import math
import msvcrt
import os
import sys
from pathlib import Path
from source_pts import source_times, at_or_after

RUN=Path(__file__).resolve().parent
WORK=RUN.parent
ROOT=WORK.parent
sys.path.insert(0,str(WORK))
from update_label_records import ASTRA_MARKER, MARKERS

DEST=ROOT/"可视化分析结果"/"Astra-6.2-Ultra"
REPORT=ROOT/"实验记录文档.txt"

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def clock(t):
    return f"{int(t)//60:02d}:{t%60:05.2f}"

def text(s):
    return str(s).strip().replace("；","，")

def film_sec(c,pts,t):
    if t==c["start"]: return 0.0
    if t==c["end"]: return (c["end"]-c["start"])*c["speed"]
    return math.ceil((at_or_after(pts,t)-c["start"])*c["speed"]*25-1e-7)/25

def chapter():
    records=[]
    for n in range(1,14):
        k=f"{n:02d}"
        a=read(RUN/f"analysis/{k}.json")
        qa=read(RUN/f"qa/{k}.json")
        visual=read(RUN/f"qa/{k}.visual.json")
        c=read(WORK/f"cases/{k}.json")
        assert qa["decoded"] and qa["sha256"]==digest(DEST/qa["file"])
        assert visual["sha256"]==qa["sha256"] and visual["checks"]
        assert a["model"]=="gpt-6.2-astra" and a["effort"]=="ultra"
        for ev in a["frames"]:
            assert (ROOT/ev["path"]).is_file(),ev
        records.append((k,a,c,qa))
    source_count=len({a["source"] for _,a,_,_ in records})
    obs=sum(len(a["observations"]) for _,a,_,_ in records)
    evidence=sum(len(a["frames"]) for _,a,_,_ in records)
    checks=sum(len(qa["frame_alignments"]) for _,_,_,qa in records)
    seen=sum(len(read(RUN/f"qa/{k}.visual.json")["checks"]) for k,_,_,_ in records)
    layers=read(RUN/"qa/model-label.json")["layers"]
    duration=sum(qa["duration_s"] for _,_,_,qa in records)
    same_audio=all(qa["audio_sha256"]==qa["reference_audio_sha256"] for _,_,_,qa in records)
    dt=datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %z")
    body=[ASTRA_MARKER,"",f"完成核验　{dt}","",
        "一　研究问题与制作条件",
        f"对照前两轮，保留来自{source_count}个文件的13个剪辑窗口、局内时钟和每段的简表指标。该轮复读关键帧、补采转折，再依据指标设计图形。成片覆盖{obs}个阶段观测点，每段的证据清单均附源秒和可回查的官播截图。",
        "模型配置　通过 Codex 调用 gpt-6.2-astra，推理强度 ultra。两路分析分别处理01–06和07–13，另一路用相同配置设计图形、编写渲染程序并导出。Ultra 是推理强度。此次调用使用 Codex 的模型调度接口。前两轮的 local-harness 与 Ollama 配置见前两章。",
        "输入　使用原《KPL官播关键团战可视化制作提示词》、配套指标简表、原片、既有HUD直接读数和已知勘误。Astra分析时可以回到录像补抽帧，改变了每段可查的图像数量与呈现方式。三版可按录像时钟作内容比较，本轮没有设置独立盲测。",
        "导出　1920×1080，25帧/秒，H.264视频与AAC原声。在2倍速源上还原局内节奏，原片终帧静音停留6秒。全片固定显示 Codex · GPT-6.2 Astra · Ultra，文件名亦带型号及推理强度。",
        "",
        "二　取证、设计与核验",
        "实验进程（北京时间）　15:48显式选择Astra模型与ultra强度，沿用13个剪辑窗口。15:49起登记7份源片的摘要，并抽查顶栏、兵线和地图。15:56起检查首批合成画面，修正文字换行及地标标注，随后用实际源PTS校准图层切换。16:02起逐片解码复验，并对关键边界作相邻帧检查。",
        "补证实例　03在08:38已可见前排到上海中塔侧石隙。05在13:37可辨普通小兵，13:39可辨正面炮车与JDG队员同到水晶前。09在16:24首见终局光束，较16:10接战的局内钟晚14秒；前两轮16:25的取样记录对应光束持续可见时刻。",
        f"原帧复判　分析员留下{evidence}条带时间和图像位置的证据。工作区 _work/astra/analysis 下每个JSON保留问题、方法、各时点的攻守判断、转折源秒、定格结论及核验范围。原片文件摘要保存在 _work/astra/provenance.json。",
        "观看顺序　从攻守问题进入团战，主画面保留完整官播。右栏共享时间轴记录双方总经济，在地图上区分当前落位和此前确认的位置。下栏按所选方法编码数值或阶段变化。出现个人经济榜时逐队抄录，队伍视野和个人到场以当时可见证据为限。",
        "科研图形检查　采用 scientific-visualization 的共同尺度、缺失断线、线型和标记冗余编码，以及对比度检查。经济顶栏遮挡时保留缺值，纵轴与单位在两队间共用。对背景#18212E检查6种文字和图线颜色，最小对比度6.06:1，蓝线用圆点、红线用方点。详见 _work/astra/qa/palette.json。",
        "时序校准　部分素材为可变帧率。按实际读到的源帧显示时间戳（PTS）更新图层；开场显示首个可用画面，片尾按既定剪辑边界定格。导播撤下小地图与水晶光束首见用两个不同的源帧登记。",
        f"导出验收　13个MP4均全程解码。在{checks}个成片时点，将官播窗口直接回查相应PTS的原始画面，并将经济、方法、活动区、个人榜或口径、字幕和型号标识与无损图层比对。每片终场定格又回查原片。"+("各片AAC数据流与相应已核验的4B成片完全相同。" if same_audio else "原声按各片技术核验记录比对。"),
        f"静音观看　逐段解码实际成片，另在{seen}个检查点读取上屏结果，回查当时的画面、顶栏或横幅。{layers}个呈现状态的固定型号区域图像摘要一致。剪辑时码和逐项记录见下文。此处两类检查点各按自己的任务计数，可相互重合。",
        "",
        "三　成片索引",
    ]
    for k,a,c,qa in records:
        body.append(f"{k}　可视化分析结果/Astra-6.2-Ultra/{qa['file']}　｜　{a['observations'][0]['clock']}–{a['observations'][-1]['clock']}　｜　{qa['duration_s']:.1f}秒　｜　{a['method']}")
    body+=["",f"合计　13段，{int(duration)//60}分{duration%60:.1f}秒。","","四　逐片观测与成片回查","源秒从该回放文件开头计算。成片秒按两倍时间映射，图层在第一帧允许显示的时刻更新。经济单位k代表千金币。"]
    for k,a,c,qa in records:
        points=sorted(a["observations"],key=lambda o:o["t"])
        pts=source_times(c["id"])
        obs_by_t={o["t"]:o for o in c["observations"]}
        extras=read(WORK/f"econ/{k}.json")
        raw={o["t"]:o for o in extras}
        raw.update(obs_by_t)
        t=a["turning_t"]
        body+=["","─"*46,f"{k}　{a['title']}",f"来源　{a['source']}　｜　源{c['start']}–{c['end']}秒　｜　蓝方{c['teams'][0]}，红方{c['teams'][1]}",
               f"攻守问题　{text(a['question'])}",f"简表方法　{a['method']}。{text(a['reason'])}",f"处理步骤　{text(a['steps'])}",
               f"本段转折　请求源秒 {t}，证据帧PTS {at_or_after(pts,t):.6f}秒，成片{clock(film_sec(c,pts,t))}。",f"定格结论　{text(a['conclusion'])}",
               "直接读数与局势　局内钟／证据帧PTS秒／成片秒　｜　蓝／红经济　｜　蓝／红累计击杀　｜　指标结果与当帧判断"]
        for o in points:
            d={**raw.get(o["t"],{}),**o}
            gold=" / ".join(f"{v:.1f}k" if isinstance(v,(int,float)) else "遮挡" for v in d.get("gold",[]))
            kills=" / ".join(str(v) if v is not None else "遮挡" for v in d.get("kills",[]))
            body.append(f"　{o['clock']}／{at_or_after(pts,o['t']):.6f}／{film_sec(c,pts,o['t']):.2f}　｜　{gold or '参见原帧'}　｜　{kills or '参见原帧'}　｜　{text(o['result'])}。{text(o['note'])}")
        for r in c["rosters"]:
            body.append(f"　个人经济榜 {r['clock']}　｜　源{r['t']}秒　｜　"+"　".join(f"{tm} {name} {v}" for tm,name,v in r["rows"]))
        body.append("原帧复查　"+text(a["audit"]))
        for f in a["frames"]:
            body.append(f"　{f['clock']}／源{f['t']}秒　｜　{text(f['evidence'])}　｜　{f['path']}")
        body.append("静音检视成片秒　"+"、".join(f"{p['film_sec']:.2f}" for p in qa["frame_alignments"])+f"。视频{qa['frames']}帧。")
        for check in read(RUN/f"qa/{k}.visual.json")["checks"]:
            body.append(f"　静音读片 {check['film_sec']}秒　｜　{check['clock']}　｜　{text(check['findings'])}")
        body.append(f"交付　可视化分析结果/Astra-6.2-Ultra/{qa['file']}\nSHA-256　{qa['sha256']}")
    return "\n".join(body)+"\n"

def publish():
    section=chapter()
    with (WORK/".record-update.lock").open("a+b") as f:
        f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_LOCK,1)
        try:
            baseline=REPORT.read_bytes()
            doc=baseline.decode("utf-8-sig").replace("\r\n","\n")
            first=MARKERS["4B"]
            assert doc.count(first)==1 and doc.count(MARKERS["8B"])==1
            historical=doc[doc.index(first):].split(ASTRA_MARKER)[0].rstrip()
            summary=("KPL 官播关键团战可视化分析｜4B、8B 与 Astra Ultra 实验记录\n2026年11月22日\n\n"
                "同一组13段官播素材，三个版本共39个成片。编号01–13跨版本对应同一剪辑窗口。第一、二部分记录Qwen3-VL 4B与8B，第三部分记录Codex调用GPT-6.2 Astra（Ultra推理强度）的取证、设计与成片核验。\n\n")
            merged=summary+historical+"\n\n"+section
            temp=REPORT.with_suffix(".astra-tmp")
            temp.write_text(merged,encoding="utf-8-sig")
            if temp.read_text(encoding="utf-8-sig")!=merged or REPORT.read_bytes()!=baseline:
                raise RuntimeError("Log changed during update")
            os.replace(temp,REPORT)
            assert REPORT.read_text(encoding="utf-8-sig")==merged
        finally:
            f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
    print(REPORT,"updated")

if __name__=="__main__":publish()
