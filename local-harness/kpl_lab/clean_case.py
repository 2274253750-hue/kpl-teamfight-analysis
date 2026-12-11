def sanitize(case, image_path, input_text, title_pair):
    # 创建新字典，只复制存在的键
    new_case = {
        'id': case.get('id'),
        'source': case.get('source'),
        'start': case.get('start'),
        'end': case.get('end'),
        'speed': case.get('speed'),
        'teams': case.get('teams'),
        'crop': case.get('crop'),
        'rosters': case.get('rosters'),
        'image': str(image_path),
        'input_text': input_text,
        'title': title_pair[0],
        'question': title_pair[1]
    }
    
    # 处理observations：仅保留t,clock,gold,kills,zones,landmarks
    observations = []
    if case.get('observations'):
        for obs in case['observations']:
            if 't' in obs and 'clock' in obs and 'gold' in obs and 'kills' in obs and 'zones' in obs and 'landmarks' in obs:
                observations.append({
                    't': obs['t'],
                    'clock': obs['clock'],
                    'gold': obs['gold'],
                    'kills': obs['kills'],
                    'zones': obs['zones'],
                    'landmarks': obs['landmarks']
                })
    new_case['observations'] = observations
    
    return new_case
