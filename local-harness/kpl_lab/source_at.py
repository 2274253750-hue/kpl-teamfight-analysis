def source_at(card, seconds, label):
    """
    用于V3-V7独立盲抄之后的冻结对照读取。
    card['snapshots'] 是每项含 sec, t, clock, gold, kills, landmarks, note, result 的 dict 列表。
    输入 seconds 为若干成片秒（如 [1.5, 3.2]）。
    每项仅选 sec<=所给秒 的最近一个，绝不取未来。
    返回列表，每行保留 sec=所给抽帧秒，source_t、clock；label V4保留原landmarks；V3保留原result和kills；V5保留原note和result；V6保留原note；其余只时钟。
    不要发明新字段值，找不到时跳过，按顺序返回。
    只能用于裁判阶段。
    """
    result = []
    snapshots = card.get('snapshots', [])
    
    for sec in seconds:
        # 找到 sec <= 当前目标秒的最近一个快照
        selected = None
        for snap in reversed(snapshots):
            if snap['sec'] <= sec:
                selected = snap
                break
        if not selected:
            continue  # 跳过找不到的秒
        
        # 准备输出行：sec + source_t + clock
        row = {
            'sec': selected['sec'],
            'source_t': selected.get('t'),
            'clock': selected.get('clock')
        }
        
        # 根据 label 设置附加字段
        if label == 'V4':
            row['landmarks'] = selected.get('landmarks')
        elif label == 'V3':
            row['result'] = selected.get('result')
            row['kills'] = selected.get('kills')
        elif label == 'V5':
            row['note'] = selected.get('note')
            row['result'] = selected.get('result')
        elif label == 'V6':
            row['note'] = selected.get('note')
        # 其余（默认）：只保留 clock，但已包含 clock

        result.append(row)
    
    return result
