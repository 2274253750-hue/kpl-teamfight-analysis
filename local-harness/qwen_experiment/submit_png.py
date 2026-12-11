import json
import os
import sys
from pathlib import Path

from local_harness import Registry

def main():
    if len(sys.argv) != 4:
        print("Usage: python submit_image.py previous_log.json input.png new_output_dir", file=sys.stderr)
        sys.exit(1)

    log_path = sys.argv[1]
    image_path = sys.argv[2]
    output_dir = sys.argv[3]

    # Check if output directory exists and not overwriting
    output_path = Path(output_dir) / "analysis.json"
    if output_path.exists():
        print(f"Error: Output file {output_path} already exists. Refusing to overwrite.", file=sys.stderr)
        sys.exit(1)

    # Load previous log
    with open(log_path, 'r') as f:
        log = json.load(f)
    
    model = log
    prompt = log["inputs"][0]["prompt"]

    # Invoke the tool
    try:
        result_text = Registry.invoke("qwen_experiment.png_vision.ask_images", model, prompt, [image_path], output_dir)
    except Exception as e:
        print(f"Error invoking tool: {e}", file=sys.stderr)
        sys.exit(1)

    # Save result if it's valid JSON
    try:
        analysis = json.loads(result_text)
        with open(output_path, 'w') as f:
            json.dump(analysis, f, indent=2)
        print(f"Analysis saved to {output_path}")
    except json.JSONDecodeError:
        print("Result text is not valid JSON, skipping save.", file=sys.stderr)

if __name__ == "__main__":
    main()
