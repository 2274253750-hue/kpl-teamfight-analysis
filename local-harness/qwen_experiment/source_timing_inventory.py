import os
import json

def verify_metrics_json(path):
    """Return the relative parent string and the two real fields calls and duration."""
    # Ensure the path is absolute and exists
    if not os.path.exists(path):
        raise FileNotFoundError(f"Metrics file not found: {path}")
    # Read the JSON
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    # Return relative parent and real fields
    rel_parent = os.path.relpath(os.path.dirname(path), os.getcwd())
    calls = data.get('calls', None)
    duration = data.get('duration', None)
    return rel_parent, calls, duration

def main():
    root = 'qwen_experiment'
    # Walk through all metrics.json files in the root
    for root_dir, dirs, files in os.walk(root):
        for file in files:
            if file == 'metrics.json':
                path = os.path.join(root_dir, file)
                try:
                    rel_parent, calls, duration = verify_metrics_json(path)
                    # Print path, calls, duration as TSV
                    print(f"{path}\t{calls}\t{duration}")
                except Exception as e:
                    print(f"Error processing {path}: {e}")

if __name__ == "__main__":
    main()
