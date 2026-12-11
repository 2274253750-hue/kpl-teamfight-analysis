from qwen_experiment.forecast import forecast

def one_side(points, index):
    history = []
    lines = []
    for p in sorted(points, key=lambda x: x['t']):
        clock_sec = int(p['clock'].split(':')[0]) * 60 + int(p['clock'].split(':')[1])
        truth = p['gold'][index]
        forecast_val = forecast(history, clock_sec)
        if truth is not None:
            history.append((clock_sec, truth))
        lines.append({
            't': p['t'],
            'clock': p['clock'],
            'side': index,
            'truth': truth,
            'forecast': forecast_val
        })
    return lines
