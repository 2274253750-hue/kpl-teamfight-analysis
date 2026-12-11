"""Update the 4B and 8B reports after matching all model-labelled video deliveries."""
import datetime
import hashlib
import json
import msvcrt
import re
from pathlib import Path

WORK = Path(__file__).resolve().parent
ROOT = WORK.parent
TITLE = "可视化分析结果"
ARCHIVE = "_work/archive_4b"
STAMP = datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %z")
REPORT = ROOT / "实验记录文档.txt"
MARKERS = {"4B": "第一部分　Qwen3-VL 4B 实验记录", "8B": "第二部分　Qwen3-VL 8B 重复实验记录"}
ASTRA_MARKER = "第三部分　Codex · GPT-6.2 Astra · Ultra 可视化实验记录"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha256(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def deliveries(size):
    records = []
    qa = WORK / ("qa" if size == "4B" else "8b/qa")
    for n in range(1, 14):
        key = f"{n:02}"
        old = read_json(qa / f"{key}.media.json")
        label_path = WORK / "labels" / size / f"{key}.json"
        receipt = read_json(label_path)
        new_name = f"{key}_Qwen3-VL-{size}_" + old["file"].split("_",1)[1]
        relative = f"{TITLE}/{size}/{new_name}"
        video = ROOT / relative
        digest = sha256(video)
        if (digest != receipt["sha256"] or new_name != receipt["file"]
                or video.stat().st_size != receipt["bytes"]
                or receipt["frames"] != old["frames"]
                or abs(receipt["duration"] - old["duration"]) > 0.001):
            raise ValueError(f"{label_path}: current video hash differs from receipt")
        if size == "4B":
            assert receipt["label_frames"] == receipt["frames"]
            assert receipt["source_sha256"] == old["sha256"] and receipt["audio_packets_equal"] and receipt["decoded"]
            original = ROOT / ARCHIVE / old["file"]
            if sha256(original) != old["sha256"]:
                raise ValueError(f"{original}: archived video hash differs from initial QA")
        elif digest != old["sha256"] or not all(p["通过"] for p in receipt["标识检查"]):
            raise ValueError(f"{label_path}: original 8B stream or model label mismatch")
        records.append(dict(key=key, old=old, path=relative, file=new_name, sha256=digest, receipt=receipt))
    return records


def update4(text, rows):
    text = text.replace("KPL 官播关键团战可视化分析｜实验记录\n",
                        "KPL 官播关键团战可视化分析｜Qwen3-VL 4B 实验记录\n", 1)
    text = re.sub(r"2026年11月22日  ·  最终核验 ([^\n]+)",
                  rf"2026年11月22日  ·  初版核验 \1\n型号标记版核验　{STAMP}", text, count=1)
    text = text.replace("见同目录《可视化分析结果》。","见《可视化分析结果/4B》。",1)
    note = (
        "型号标记版沿用初版的4B推理、分析图层和原声，画面及文件名均标有Qwen3-VL 4B。"
        "逐帧检测可见型号并核对音频数据包一致性，逐片交付校验单位于 _work/labels/4B。初版视频和哈希分别保留在 _work/archive_4b/ 与 _work/qa/。\n"
        "读片勘误　02局内13:01，顶栏为北京39.0k、上海40.3k，上海领先1.3k，原画面判断句写作0.3k。"
        "08局内11:23，JDG资源计数已由2升至3，11:25出现暗影主宰横幅，11:29计数维持3。"
        "4B保留初版图层供逐帧追溯，8B成片已更新这两处判断句。\n"
    )
    text = text.replace("共记录81个", note + "共记录81个", 1)
    for row in rows:
        old = row["old"]
        orig_name = old["file"]
        text = text.replace(f"{row['key']}　{orig_name}　｜", f"{row['key']}　{row['path']}　｜", 1)
        text = text.replace(f"导出验证　{orig_name}　｜", f"型号标记版　{row['path']}　｜", 1)
        text = text.replace("SHA-256　" + old["sha256"],
            f"本次交付 SHA-256　{row['sha256']}\n"
            f"初版归档　{ARCHIVE}/{orig_name}\n"
            f"初版核验 SHA-256　{old['sha256']}",1)
    return text


def update8(text, rows):
    text = text.replace("完成核验　","初版核验　",1)
    text = text.replace("\n\n一　实验设计",f"\n型号标记版核验　{STAMP}\n\n一　实验设计",1)
    text = text.replace("三　逐段记录",
        "三　成片索引\n"
        "文件名和画面均标明Qwen3-VL 8B。已逐片检查片头、中段及片尾的型号标识，改名后文件摘要与首次导出一致。逐片交付核验单保存在 _work/labels/8B。\n"
        + "\n".join(f"{row['key']}　{row['path']}　｜　{row['old']['duration']:.1f}秒" for row in rows)
        + "\n\n四　逐段记录",1)
    for row in rows:
        old = row["old"]
        text = text.replace(f"{row['key']}　{old['file']}\n", f"{row['key']}　{row['path']}\n", 1)
        text = text.replace("SHA-256　" + old["sha256"],"本次交付 SHA-256　" + row["sha256"],1)
    return text


def save_section(size, generated=None, *, path=None):
    """Publish one chapter, preserving the other chapter and the document preface."""
    path = REPORT if path is None else path
    rows = deliveries(size)
    # Serialise read/replace across the two independently callable report generators.
    with (WORK / ".record-update.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        try:
            baseline = path.read_bytes() if path.exists() else b""
            doc = baseline.decode("utf-8-sig").replace("\r\n", "\n")
            if not doc:
                doc = "\n\n".join(MARKERS.values()) + "\n"
            positions = []
            for marker in MARKERS.values():
                found = list(re.finditer(r"^" + re.escape(marker) + r"\n", doc, re.M))
                if len(found) != 1:
                    raise ValueError(f"Missing or repeated chapter marker: {marker}")
                positions.append(found[0])
            if positions[0].end() > positions[1].start():
                raise ValueError("The 4B section must precede the 8B section.")
            third = re.search(r"^" + re.escape(ASTRA_MARKER) + r"$", doc, re.M)
            last_qwen = third.start() if third else len(doc)
            if last_qwen < positions[1].end():
                raise ValueError("Astra section is before the 8B section")
            start, end = ((positions[0].end(), positions[1].start()) if size == "4B"
                          else (positions[1].end(), last_qwen))
            source = doc[start:end] if generated is None else generated
            if "型号标记版核验　" not in source:
                source = (update4 if size == "4B" else update8)(source, rows)
            for r in rows:
                if source.count(r["path"]) < 2 or "本次交付 SHA-256　" + r["sha256"] not in source:
                    raise ValueError(f"Missing current delivery entry for {r['file']}")
                if size == "4B" and "初版核验 SHA-256　" + r["old"]["sha256"] not in source:
                    raise ValueError(f"Missing archive entry for {r['old']['file']}")
            if generated is not None:
                source = source.rstrip("\n") + ("\n\n" if end < len(doc) else "\n")
            changed = doc[:start] + source + doc[end:]
            if changed != doc or not baseline:
                if (path.read_bytes() if path.exists() else b"") != baseline:
                    raise RuntimeError(f"Concurrent change to {path}")
                temp = path.with_suffix(".labels-tmp")
                temp.write_text(changed,encoding="utf-8-sig")
                temp.replace(path)
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


def main():
    for size in MARKERS:
        save_section(size)


if __name__ == "__main__":
    main()
