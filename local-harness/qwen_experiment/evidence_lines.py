from qwen_experiment.read_cached_ocr import read_cached_ocr
def evidence_lines(bundle, cache_dir, budget):
    lines = []
    frame_count = len(bundle['frames'])
    budget_per_frame = budget // frame_count

    # Process frames
    for frame in bundle['frames']:
        t = frame['t']
        sha256 = frame['sha256']
        ocr_text = read_cached_ocr(frame, cache_dir, budget_per_frame)
        lines.append(f"成片 {t} {sha256} {ocr_text}")

    # Process source rows
    for row in bundle['source']:
        t = row['t']
        clock = row['clock']
        evidence = row['evidence']
        lines.append(f"同局官播 {t} {clock} {evidence}")
    lines.append("冻结分项截图")
    return lines
