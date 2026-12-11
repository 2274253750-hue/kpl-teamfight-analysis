def econ_targets(card):
    targets = []
    opportunities = card['film_opportunities']['V1']
    snapshots = card['snapshots']
    
    for i, opp in enumerate(opportunities):
        clock_str = opp.split(' ')[0]  # 提取首个局内钟
        clock = clock_str  # 保留原始字符串用于匹配
        
        # 找匹配的snapshot
        matched = []
        for snap in snapshots:
            if snap['clock'] == clock:
                matched.append({
                    't': snap['t'],
                    'sec': snap['sec'],
                    'clock': snap['clock'],
                    'opp_index': i
                })
        
        if matched:
            targets.extend(matched)
        else:
            # 无匹配的单独保留（待画面评审）
            targets.append({
                't': None,
                'sec': None,
                'clock': clock,
                'opp_index': i,
                'type': 'pending_review'
            })
    
    return targets
