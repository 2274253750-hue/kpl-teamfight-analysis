from kpl_lab.material import load_case

def times(n):
    c = load_case(n, 'auto', '4b')
    obs = c['observations']
    t_vals = [obs[0]['t'], obs[len(obs)//2]['t'], obs[-1]['t']]
    result = [(t - c['start']) * c['speed'] for t in t_vals] + [(c['end'] - c['start']) * c['speed'] + 1]
    return result
