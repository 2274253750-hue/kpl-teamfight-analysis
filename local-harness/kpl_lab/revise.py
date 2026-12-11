# kpl_lab/revise.py
import os
import json
import sys
from pathlib import Path
from typing import List, Optional, Any, Dict

import local_harness
from local_harness import Registry, load_plugin

def main():
    import argparse
    parser = argparse.ArgumentParser(description='CLI for revising draft with local_harness')
    parser.add_argument('size', type=str, help='Size identifier (e.g., "small", "medium", "large")')
    parser.add_argument('mode', type=str, help='Mode identifier (e.g., "draft", "revise", "final")')
    parser.add_argument('NN', type=str, help='Model identifier or name')
    parser.add_argument('config', type=str, help='Configuration file path')
    parser.add_argument('parentconfig', type=str, help='Parent configuration directory')
    parser.add_argument('kind', type=str, choices=['text', 'watch'], help='Kind: text (read-only draft) or watch (real image inspection)')
    parser.add_argument('evidence', nargs='*', type=str, help='List of evidence image paths (optional)')

    args = parser.parse_args()

    # Build base path
    parent = Path(__file__).parent / 'runs' / args.parentconfig / args.size / args.mode / args.NN
    base = parent  # Base is same structure as config output

    # Read original analysis.json
    analysis_path = parent / 'analysis.json'
    if not analysis_path.exists():
        raise FileNotFoundError(f"analysis.json not found at {analysis_path}")

    with open(analysis_path, 'r', encoding='utf-8') as f:
        original = json.load(f)

    # Generate revision text (in-place modification of original)
    revision = original.copy()
    # Do not modify original if kind == 'text'
    if args.kind == 'text':
        revision = original  # Read-only, no modification
    else:  # kind == 'watch'
        # In watch mode, we can modify images if needed, but don't change structure
        # For now, we just keep original for safety
        revision = original

    # Prepare images for draft
    images: List[str] = []
    if args.kind == 'watch':
        images = args.evidence  # Use real paths
    elif args.kind == 'text':
        images = []  # Read-only, no real images

    # Load plugins
    registry = Registry()
    load_plugin(registry, __file__.replace('revise.py', 'plugins.py'))

    # Construct draft request
    draft_kwargs = {
        'n': args.NN,
        'mode': args.mode,
        'model': f'qwen3-vl:{args.size}b-instruct-q4_K_M',
        'skills': [],
        'images': images,
        'log_dir': str(base),
        'revision': revision
    }

    # Invoke draft
    r = registry.get('draft')
    if r is None:
        raise ValueError("Draft plugin not found in registry")

    # Invoke with draft_kwargs
    try:
        result = r.invoke('draft', draft_kwargs)
        print("Draft revision invoked successfully.")
        # Output result for debugging
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"Error invoking draft: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
