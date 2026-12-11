from kpl_lab.material import load_case

def actual_observations():
    observations_list = []
    load_case_data = load_case('01', 'auto', '4b')
    for obs in load_case_data['observations']:
        observations_list.append((obs['t'], obs['clock'], obs['kills']))
    return observations_list
