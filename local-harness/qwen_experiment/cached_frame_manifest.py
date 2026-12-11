import os
import json
import hashlib
import sys
from pathlib import Path
from kpl_lab.material import load_case

def get_sha256(filepath):
    sha256_hash = hashlib.sha256()
    with open(filepath, "rb") as f:
        # Read the file in chunks to handle large files
        for chunk in iter(lambda: f.read(4096), b""):
            sha256_hash.update(chunk)
    return sha256_hash.hexdigest()

def validate_frame_range(frame_path, case):
    """Validate that the frame exists and its timestamp is within case's start/end range."""
    # Get the actual seconds from the filename (like "01_1.800_top_quarter.jpg" -> 1.800)
    parts = frame_path.stem.split("_", maxsplit=2)
    if len(parts) < 2:
        raise ValueError(f"Invalid filename format: {frame_path.name}")
    try:
        source_seconds = float(parts[1])
    except ValueError:
        raise ValueError(f"Invalid seconds format in filename: {frame_path.name}")
    
    if not (case['start'] <= source_seconds <= case['end']):
        raise ValueError(f"Frame {frame_path.name} seconds {source_seconds} is out of range [{case['start']}, {case['end']}]")
    
    # Check if file exists
    if not frame_path.exists():
        raise FileNotFoundError(f"Frame file does not exist: {frame_path}")

def process_frame_path(frame_path, case, base_source_dir):
    """Process a single frame path and return a dict with required fields."""
    # Extract frame info from filename
    parts = frame_path.stem.split("_", maxsplit=2)
    if len(parts) < 2:
        raise ValueError(f"Invalid filename format: {frame_path.name}")
    # We assume the format is: <region_id>_<source_seconds>_<region>.jpg
    # e.g., "01_1.800_top_quarter.jpg" -> region='top_quarter', source_seconds=1.800
    region = parts[2] if len(parts) > 2 else "top_quarter"  # fallback to default
    source_seconds = float(parts[1])
    
    # Validate the frame
    validate_frame_range(frame_path, case)
    
    # Get SHA256
    sha256 = get_sha256(frame_path)
    
    # Get source (original video) path
    source_path = base_source_dir / case['source']
    if not source_path.exists():
        raise FileNotFoundError(f"Source video not found: {source_path}")
    
    return {
        "path": str(frame_path.resolve()),
        "source_seconds": source_seconds,
        "region": region,
        "sha256": sha256,
        "source": str(source_path.resolve())
    }

def main():
    if len(sys.argv) < 2:
        print("Usage: python script.py <frame1.jpg> <frame2.jpg> ...", file=sys.stderr)
        sys.exit(1)

    # Assume the first argument is the case number n
    try:
        n = int(sys.argv[1])
    except ValueError:
        print("First argument must be a valid case number (integer).", file=sys.stderr)
        sys.exit(1)
    
    # Get the base source directory
    base_source_dir = Path('..') / '比赛回放选材'
    if not base_source_dir.exists():
        print(f"Base source directory not found: {base_source_dir}", file=sys.stderr)
        sys.exit(1)
    
    # Load case data
    try:
        c = load_case(n, 'auto', '4b')
    except Exception as e:
        print(f"Error loading case {n}: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Get list of frame paths from command line
    frame_paths = []
    for i in range(2, len(sys.argv)):
        frame_path = Path(sys.argv[i])
        if not frame_path.exists():
            print(f"Frame file not found: {frame_path}", file=sys.stderr)
            sys.exit(1)
        frame_paths.append(frame_path)

    # Validate all frames and collect results
    results = []
    for frame_path in frame_paths:
        try:
            result = process_frame_path(frame_path, c, base_source_dir)
            results.append(result)
        except Exception as e:
            print(f"Error processing {frame_path}: {e}", file=sys.stderr)
            continue

    # Output JSON list
    print(json.dumps(results, ensure_ascii=False, indent=None))

if __name__ == "__main__":
    main()
