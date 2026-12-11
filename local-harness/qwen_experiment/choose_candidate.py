from qwen_experiment.v_pool import v_pool
from qwen_experiment.break_ties import break_ties

def choose(totals):
    selected = v_pool(totals)
    result = break_ties(selected)
    if result is None or len(result) == 0:
        return ([], '待核')
    else:
        config_names = [item['config'] for item in result]
        return (config_names, '已选')
