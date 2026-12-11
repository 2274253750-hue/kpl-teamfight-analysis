#!/usr/bin/env python3
# qwen_experiment/paired_v_summary.py

import argparse
import json
import os
from qwen_experiment.total_v_by_case import load_total_v
from qwen_experiment.film_pairs_by_key import paired_rows
from collections import defaultdict
import statistics

def group_value(groups):
    if len(groups) != 4:
        return None
    if any(v is None for v in groups):
        return None
    return statistics.mean(groups)

def summarize_joint(rows):
    all_count = len(rows)
    a_count = sum(1 for r in rows if r[1] is not None)
    b_count = sum(1 for r in rows if r[2] is not None)
    both_count = sum(1 for r in rows if r[1] is not None and r[2] is not None)
    
    better = 0
    equal = 0
    worse = 0
    diff_list = []
    
    for r in rows:
        a, b = r[1], r[2]
        if a is not None and b is not None:
            diff = b - a
            if diff > 0:
                better += 1
                diff_list.append(diff)
            elif diff < 0:
                worse += 1
                diff_list.append(diff)
            else:
                equal += 1
    
    return {
        'all_count': all_count,
        'a_count': a_count,
        'b_count': b_count,
        'both_count': both_count,
        'better': better,
        'equal': equal,
        'worse': worse,
        'diff_list': diff_list
    }

def main():
    parser = argparse.ArgumentParser(description="Summarize paired V values by size and mode groups.")
    parser.add_argument("A_jsonl", type=str, help="Path to A.jsonl")
    parser.add_argument("B_jsonl", type=str, help="Path to B.jsonl")
    parser.add_argument("coverage_tsv", type=str, help="Path to coverage.tsv")
    args = parser.parse_args()

    # Load total_v for both files
    total_v_a = load_total_v(args.A_jsonl)
    total_v_b = load_total_v(args.B_jsonl)

    # Generate paired rows
    paired_rows_list = paired_rows(args.coverage_tsv, total_v_a, total_v_b)

    # Group by size and mode
    groups = defaultdict(list)
    for row in paired_rows_list:
        key = f"{row['size']}:{row['mode']}"
        groups[key].append(row)

    # Initialize summary for each group
    summaries = {}
    for key in groups:
        if len(groups[key]) < 24:  # Ensure 24 rows per group for consistency
            print(f"Warning: Group {key} has only {len(groups[key])} rows, expecting 24.")
        summaries[key] = summarize_joint(groups[key])

    # Prepare output for 4:auto, 4:guided, 8:auto, 8:guided
    output_groups = [
        "4:auto", "4:guided", "8:auto", "8:guided"
    ]

    # Collect group summaries for output
    results = {}
    for group in output_groups:
        if group in summaries:
            summary = summaries[group]
            avg_diff = group_value([s['diff_list'] for s in [summaries[group]] if s['diff_list']]) if summaries[group].get('diff_list') else None
            results[group] = {
                'all_count': summary['all_count'],
                'a_count': summary['a_count'],
                'b_count': summary['b_count'],
                'both_count': summary['both_count'],
                'better': summary['better'],
                'equal': summary['equal'],
                'worse': summary['worse'],
                'avg_diff': avg_diff
            }
        else:
            # If group not found, initialize with empty values
            results[group] = {
                'all_count': 0,
                'a_count': 0,
                'b_count': 0,
                'both_count': 0,
                'better': 0,
                'equal': 0,
                'worse': 0,
                'avg_diff': None
            }

    # Compute final average of avg_diff across all four groups
    valid_avg_diffs = [results[group]['avg_diff'] for group in output_groups if results[group]['avg_diff'] is not None]
    final_avg_diff = group_value(valid_avg_diffs) if len(valid_avg_diffs) == 4 else None

    # Output results
    print("Group\tAll Count\tA Count\tB Count\tBoth Count\tBetter\tEqual\tWorse\tAvg Diff")
    for group in output_groups:
        res = results[group]
        avg_diff_str = f"{res['avg_diff']:.2f}" if res['avg_diff'] is not None else "null"
        print(f"{group}\t{res['all_count']}\t{res['a_count']}\t{res['b_count']}\t{res['both_count']}\t{res['better']}\t{res['equal']}\t{res['worse']}\t{avg_diff_str}")

    # Final average
    if final_avg_diff is not None:
        print(f"\nFinal Average Difference (Across All Groups): {final_avg_diff:.2f}")
    else:
        print("\nFinal Average Difference: null (not all groups have valid avg_diff)")

if __name__ == "__main__":
    main()
