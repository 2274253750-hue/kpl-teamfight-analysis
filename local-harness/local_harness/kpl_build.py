import json
import os
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, Any, Optional

import jsonschema
from local_harness.provider import OpenAIProvider
from local_harness.engine import Session
from local_harness.utils import safe_save_file, load_json, validate_json_schema

def main():
    if len(sys.argv) != 2:
        print("Usage: python -m local_harness.kpl_build <tasks.json>", file=sys.stderr)
        sys.exit(1)

    tasks_file = sys.argv[1]
    if not os.path.exists(tasks_file):
        print(f"Error: Task file '{tasks_file}' not found.", file=sys.stderr)
        sys.exit(1)

    tasks = load_json(tasks_file)
    if not isinstance(tasks, list):
        print("Error: Task list must be an array.", file=sys.stderr)
        sys.exit(1)

    # Schema validation for each task
    task_schema = {
        "type": "array",
        "items": {
            "type": "object",
            "required": ["model", "prompt", "context_files", "target"],
            "properties": {
                "model": {"type": "string"},
                "prompt": {"type": "string"},
                "context_files": {"type": "array", "items": {"type": "string"}},
                "target": {"type": "string"},
                "overwrite": {"type": "string", "enum": ["overwrite", "merge", "skip"], "default": "overwrite"}
            }
        }
    }

    # Validate schema
    jsonschema.validate(tasks, task_schema)

    # Set up provider and engine
    provider = OpenAIProvider(base_url="http://127.0.0.1:11434/v1", model="qwen3-vl:4b-instruct-q4_K_M")
    engine = Session(provider)

    # Output directory
    output_dir = Path("kpl_lab")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Process each task
    for i, task in enumerate(tasks):
        model = task["model"]
        prompt = task["prompt"]
        context_files = task.get("context_files", [])
        target = task["target"]
        overwrite = task.get("overwrite", "overwrite")

        # Validate target path
        target_path = output_dir / target
        if not target_path.parent.exists():
            print(f"Error: Target directory '{target_path.parent}' does not exist.", file=sys.stderr)
            sys.exit(1)

        # Ensure target directory exists
        target_path.parent.mkdir(parents=True, exist_ok=True)

        # Load context files
        context_content = []
        for file_path in context_files:
            rel_path = Path(file_path)
            if not rel_path.exists():
                print(f"Error: Context file '{file_path}' not found.", file=sys.stderr)
                sys.exit(1)
            with open(rel_path, "r", encoding="utf-8") as f:
                content = f.read()
                context_content.append(content)

        # Build prompt with context
        full_prompt = f"{prompt}\n\nContext:\n" + "\n".join(context_content)

        try:
            # Generate with model
            response = engine.generate(full_prompt, model=model)
            raw_reply = response

            # Extract code block or use raw reply
            code_block = None
            lines = raw_reply.strip().split("\n")
            for line in lines:
                if line.strip().startswith("```"):
                    start = line.find("```")
                    start += 1
                    code_start = start
                    for i, l in enumerate(lines[code_start:]):
                        if l.strip() == "```":
                            code_block = "\n".join(lines[code_start:i])
                            break
                    break
            if not code_block:
                code_block = raw_reply.strip()

            # Save raw reply to a temporary file
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".txt")
            temp_file.write(raw_reply.encode("utf-8"))
            temp_file.close()

            # Save code block
            target_file = target_path
            if target_file.suffix == ".py":
                with open(target_file, "w", encoding="utf-8") as f:
                    f.write(code_block)
                # Validate Python file
                try:
                    compile(code_block, target_file, "exec")
                except Exception as e:
                    print(f"Error compiling {target_file}: {e}", file=sys.stderr)
                    sys.exit(1)
            else:
                with open(target_file, "w", encoding="utf-8") as f:
                    f.write(code_block)

            # Log success
            print(f"✅ Task {i + 1}: {target} generated successfully.")

        except Exception as e:
            print(f"❌ Task {i + 1}: {target} generation failed: {e}", file=sys.stderr)
            sys.exit(1)

if __name__ == "__main__":
    main()