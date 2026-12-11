import sys
import json
from qwen_experiment.total_v_by_case import load_total_v
from qwen_experiment.film_pairs_by_key import paired_rows
from qwen_experiment.join_group import join_group
from qwen_experiment.mean_four import final_mean

def main():
    if len(sys.argv) != 4:
        print("Usage: python -m qwen_experiment.report_paired A.jsonl B.jsonl coverage.tsv", file=sys.stderr)
        sys.exit(1)
    a_file, b_file, coverage_file = sys.argv[1:4]
    
    v_a = load_total_v(a_file)
    v_b = load_total_v(b_file)
    rows = paired_rows(coverage_file, v_a, v_b)
    
    groups = {}
    for row in rows:
        size = row.get('size', '0')
        mode = row.get('mode', 'manual')
        key = (size, mode)
        if key not in groups:
            groups[key] = []
        groups[key].append(row)
    
    group_results = []
    for (size, mode), rows_group in groups.items():
        result = join_group(rows_group)
        group_results.append({
            'size': size,
            'mode': mode,
            **result
        })
    
    means = [g['mean_delta'] for g in group_results]
    equal_group_mean = final_mean(means)
    
    print(json.dumps({
        'groups': group_results,
        'equal_group_mean': equal_group_mean
    }, indent=None))

if __name__ == '__main__':
    main()
