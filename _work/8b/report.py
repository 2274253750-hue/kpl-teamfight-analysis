"""Regenerate the 8B chapter of the combined experiment record."""
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

RUN=Path(__file__).resolve().parent
WORK=RUN.parent
ROOT=WORK.parent
sys.path.insert(0,str(WORK))
from update_label_records import save_section

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def concise(s):
    return str(s).replace("；","，").replace(";","，")

def main():
    meta=load(RUN/"model-info.json")
    cases=[]
    for i in range(1,14):
        key=f"{i:02}"
        case=load(RUN/f"cases/{key}.json")
        base=load(WORK/f"model/{key}.json")
        model=load(RUN/f"model/{key}.json")
        review=load(RUN/f"model/{key}.review.json")
        media=load(RUN/f"qa/{key}.media.json")
        qa=load(RUN/f"qa/{key}.check.json")
        freeze=load(RUN/f"qa/{key}.source-frame.json")
        assert not (model["plugins"] or model["skills"] or model["tools"])
        assert model["model"]==meta["model"] and model["input_text"]==base["input_text"]
        assert [f["input_jpeg_sha256"] for f in base["frames"]]==[f["input_jpeg_sha256"] for f in model["frames"]]
        assert media["caption"]==review["caption"] and qa["expected_caption"]==review["caption"]
        assert qa["passed"] and media["decoded"]
        delivery=load(WORK/f"labels/8B/{key}.json")
        assert media["sha256"]==qa["sha256"]==digest(ROOT/"可视化分析结果"/"8B"/delivery["file"])
        cases.append((key,case,model,review,media,qa,freeze))
    counts=Counter(x[3]["disposition"] for x in cases)
    duration=sum(x[4]["duration"] for x in cases)
    points=sum(len(x[5]["checks"]) for x in cases)
    elapsed=sum(x[2]["duration_s"] for x in cases)
    stamp=datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    info=[
        "KPL 官播关键团战可视化分析｜Qwen3-VL 8B 重复实验",
        f"完成核验　{stamp}",
        "",
        "一　实验设计",
        f"使用与4B实验相同的13段官播回放。13个8B成片位于《可视化分析结果/8B》，总时长{int(duration)//60}分{duration%60:.1f}秒。",
        f"模型　{meta['model']}，Q4_K_M。Ollama报告主模型参数量为{meta['parameter_count']:,}，视觉投影模块另有{meta['projector_parameter_count']:,}个参数。",
        "调用　local-harness 的 OpenAIProvider.complete，通过本机 Ollama 的 OpenAI 兼容接口完成推理。两轮均直接调用模型适配器，local-harness 的 skill、插件和工具列表均为空。",
        "受控输入　逐例读取4B最终调用存档中的文本，按相同的三个源时间点从回放重新取图。核对39张源帧JPEG的SHA-256后，按相同的排列和压缩设置生成拼图。模型输入含已核实的观测和候选方法，本轮评估的是据此解释团战的能力。",
        "推理设置　temperature=0，max_tokens=650，JSON对象输出。每个片段独立请求一次。模型原答、文本哈希、图像哈希、起止时间均写入 _work/8b/model。",
        f"模型调用　{cases[0][2]['started'][11:19]} 开始第一段，{cases[-1][2]['finished'][11:19]} 收到最后一段。13次请求的耗时合计{elapsed:.2f}秒。",
        "",
        "二　复核和导出",
        "按每段观测表核对8B回答中的时间、队名、地标和差值。片尾展示复核后的8B结论，原答保存在调用记录。各段最终字幕的编辑决定如下。",
        "　"+"　".join(f"{k} {v}段" for k,v in counts.items()),
        "8B成片按同一批源片重渲染。每段保留同步原声、经济双线、已确认活动区域及一项简表方法。02中两次十人个人经济榜分别登记，09在终局动画收起场上数据。",
        "复核还纠正了两处旧观测文案。02在13:01的顶栏为北京39.0k、上海40.3k，领先额为1.3k。08在11:23已见JDG资源计数升至3，11:25出现主宰横幅，11:29计数仍为3。两处改动写入8B渲染快照，给模型的文本按4B原始存档重放。",
        f"13个MP4全部逐帧解码视频和音轨。另在{points}个既有取证时点将8B成片与已按源帧核过的4B成片对齐，分别比较主画面、经济、方法、地图和个人榜区域。8B片尾字幕和型号标记另与本轮定格图核对，每段末帧主画面也直接与原片比较。",
        "输出为1920×1080、25帧/秒、H.264及AAC音轨，按局内节奏播放，末帧停留6秒。经济遮挡时断线，活动区保留最后可确认的时间。逐段对照模型表现时可查阅两轮保存的原答，成片字幕另含编审修订。",
        "",
        "三　逐段记录",
    ]
    for key,c,m,r,v,q,z in cases:
        st=m["structured"] or {}
        source_times="、".join(str(a["source_seconds"]) for a in m["frames"])
        info.extend(["","─"*44,f"{key}　{v['file']}",
          f"源素材　{c['source']}，源秒 {c['start']}–{c['end']}，局内 {c['observations'][0]['clock']}–{c['observations'][-1]['clock']}。蓝方 {c['teams'][0]}，红方 {c['teams'][1]}。",
          f"分析问题　{c['question']}",f"简表方法　{c['method']}。{concise(c['reason'])}",f"计算或对照　{concise(c['steps'])}",
          f"本地推理　输入源秒 {source_times}，耗时 {m['duration_s']:.2f} 秒。逐帧摘要和推理原件见 _work/8b/model/{key}.json。",
          f"8B原答字幕　{st.get('caption',m['raw_response'])}",
          f"编审　{r['disposition']}。{concise(r['decision'])}",
          f"8B片尾　{r['caption']}",
          "成片回查　按蓝／红顺序读取经济，单位为k金币。经济与个人榜位于右栏，方法在左下，活动区在右中。"])
        for row in q["checks"]:
            info.append(f"　成片{row['export_sec']}秒，源{row['t']}秒，局内{row['clock']}　｜　经济 {row['economic']}　｜　方法 {concise(row['method'])}　｜　位置 {row['map']}")
        for board in c["rosters"]:
            info.append(f"　个人榜 {board['clock']}，源{board['t']}秒。"+"　".join(f"{team} {name} {value}" for team,name,value in board["rows"]))
        info.extend([f"定格复核　成片{z['film_seconds']:.2f}秒回查源{z['source_seconds']}秒，主画面缩至448×252后的RGB平均绝对差为{z['mean_abs_rgb_error_end_frame']:.3f}（0–255）。",f"文件　{v['duration']:.2f}秒，{v['frames']}帧。SHA-256　{v['sha256']}"])
    save_section("8B","\n".join(info)+"\n")
    print(len(cases),points,elapsed,counts,duration)

if __name__=="__main__":main()
