import kpl_lab.list_pairs
import qwen_experiment.panel0_cell

for line in kpl_lab.list_pairs.list_pairs('baseline','summary','qwen_experiment'):
    size, mode, n, _, _ = line
    qwen_experiment.panel0_cell.run_cell(size, mode, n)
