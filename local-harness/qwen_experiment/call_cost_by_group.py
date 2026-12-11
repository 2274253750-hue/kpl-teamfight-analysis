import csv
import os
from qwen_experiment.call_cost_group import summarize_cost

def main():
    import sys
    if len(sys.argv) != 2:
        print("Usage: python -m qwen_experiment.call_cost_by_group input.tsv", file=sys.stderr)
        sys.exit(1)
    
    input_path = sys.argv[1]
    output = sys.stdout

    # Read the input TSV file
    with open(input_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter='\t')
        rows = list(reader)

    # Group by relative_path's first 3 levels: config, size, mode
    # Split by Windows-style path separator
    groups = {}
    for row in rows:
        path = row['relative_path']
        parts = path.split('\\')  # Windows path separator
        if len(parts) < 3:
            continue  # Skip if insufficient parts
        config = parts[0]
        size = parts[1]
        mode = parts[2]
        key = (config, size, mode)
        if key not in groups:
            groups[key] = []
        groups[key].append(row)

    # Process each group
    results = []
    for key, rows in groups.items():
        config, size, mode = key
        cost_summary = summarize_cost(rows)
        results.append({
            'config': config,
            'size': size,
            'mode': mode,
            'calls': cost_summary[0],
            'prompt_tokens_sum': cost_summary[1],
            'completion_tokens_sum': cost_summary[2],
            'median_client_seconds': cost_summary[3]
        })

    # Write results to stdout
    writer = csv.DictWriter(output, fieldnames=['config', 'size', 'mode', 'calls', 'prompt_tokens_sum', 'completion_tokens_sum', 'median_client_seconds'], delimiter='\t')
    writer.writeheader()
    for row in results:
        writer.writerow(row)

if __name__ == '__main__':
    main()
