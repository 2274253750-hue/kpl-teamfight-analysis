import csv
import sys
import json
import os
import codecs

# Import local harness registry and inputs function
from local_harness import Registry
from qwen_experiment.dispute_inputs import inputs

def main():
    # Parse command line arguments
    if len(sys.argv) != 3:
        print("Usage: python -X utf8 -m qwen_experiment.dispute_manifest QUEUE.tsv", file=sys.stderr)
        sys.exit(1)

    queue_file = sys.argv[1]
    output_dir = sys.argv[2]

    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    # Initialize registry with the inputs tool
    r = Registry()
    r.add_tool('inputs', '取得冻结的同局原帧与导出帧', {'type': 'object'}, inputs)

    # Open the queue file with UTF-8-SIG encoding
    with open(queue_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f, delimiter='\t')
        for row in reader:
            try:
                # Invoke the inputs tool
                result = r.invoke('inputs', dict(row=row))

                # Create output filename
                output_file = os.path.join(output_dir, f"{row['config']}_{row['size']}_{row['mode']}_{row['n']}_{row['item']}_{row['opportunity']}.json")

                # Write JSON per line
                with open(output_file, 'w', encoding='utf-8') as outf:
                    json.dump(result, outf, ensure_ascii=False, indent=None)

                # Print to stdout for compatibility with original command
                print(json.dumps(result))

            except Exception as e:
                # Print error to stderr and raise
                print(f"Error processing row: {row}", file=sys.stderr)
                print(f"Error: {str(e)}", file=sys.stderr)
                raise e

if __name__ == "__main__":
    main()
