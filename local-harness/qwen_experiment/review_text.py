from qwen_experiment.read_cached_ocr import read_cached_ocr

def review_text(bundle, template, cache_dir, total_budget):
    lines = []
    criterion = bundle['criterion']
    template = template.format(criterion=criterion)
    lines.append(template)
    
    # Movie frames
    for frame in bundle['frames']:
        ocr_text = read_cached_ocr(frame, cache_dir, total_budget // len(bundle['frames']))
        lines.append(f"{frame['t']:.2f}秒 {frame['sha256']} {ocr_text}")
    
    # Official source frames
    for src in bundle['source']:
        lines.append(f"{src['t']:.2f}秒 {src['clock']} {src['evidence']}")
    
    # Item image
    lines.append("物品图片")
    
    # Status line
    lines.append('{"status": "待审核", "rating": "null", "quote": "电影时间：00:00:00，理由：未提供具体理由"}')
    
    return "\n".join(lines)
