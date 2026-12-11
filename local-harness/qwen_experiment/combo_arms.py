from qwen_experiment.combo_name import combo_name

def arms(region, skill):
    return {
        'full': combo_name(region, skill),
        'no_skill': 'supplied_' + region,
        'no_extra_image': {
            'kpl_lab/skills/economy': 'economy_config',
            'kpl_lab/skills/map': 'group4'
        }[skill],
        'neither': 'empty_config'
    }
