import pathlib
import hashlib
import time
import os
from PIL import Image

def panel_pair(frame, mode, out_dir):
    """
    Generate two canvases from the SAME original frame:
    1. One with inspected crop enabled (via inspect_panel)
    2. One with crop omitted (via review_canvas)

    Preserves trace: file paths, hashes, elapsed time, mode, tool calls.
    """
    # Ensure out_dir exists
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Record start time
    start_time = time.time()

    # Load the local harness registry and plugins
    from local_harness import Registry
    registry = Registry()
    from kpl_lab.panels import inspect_panel
    from kpl_lab.compare_canvas import compose

    # Register tools for execution (even if they're already loaded, we ensure they're in registry)
    registry.add_tool('inspect_panel', 'Crop actual export', {
        'type': 'object', 'properties': {
            'image': {'type': 'string'},
            'mode': {'type': 'string'},
            'log_dir': {'type': 'string'}
        }
    }, inspect_panel)

    registry.add_tool('review_canvas', 'Fixed budget frame with optional crop', {
        'type': 'object'
    }, compose)

    # Prepare log directory for inspection
    log_dir = out_dir / "inspection_logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    # Step 1: Inspect the frame with crop enabled
    try:
        inspect_result = inspect_panel(
            image=str(frame),
            mode=mode,
            log_dir=str(log_dir)
        )
        inspected_crop_path = inspect_result[0]
        inspect_sha256 = inspect_result[1]
        inspect_size = inspect_result[2]
        inspect_extrema = inspect_result[3]
    except Exception as e:
        raise RuntimeError(f"Failed to inspect panel for mode {mode}: {e}")

    # Step 2: Generate review canvas with crop included
    review_canvas_with_crop = out_dir / f"review_with_crop_{mode}.jpg"
    compose(
        full_frame=str(frame),
        crop_or_none=str(inspected_crop_path),
        dest=str(review_canvas_with_crop)
    )

    # Step 3: Generate review canvas with crop omitted
    review_canvas_without_crop = out_dir / f"review_without_crop_{mode}.jpg"
    compose(
        full_frame=str(frame),
        crop_or_none=None,
        dest=str(review_canvas_without_crop)
    )

    # Step 4: Record metadata
    metadata = {
        'original_frame': str(frame),
        'mode': mode,
        'inspection_crop_path': str(inspected_crop_path),
        'inspection_sha256': inspect_sha256,
        'inspection_size_bytes': inspect_size,
        'inspection_extrema': inspect_extrema,
        'review_with_crop': str(review_canvas_with_crop),
        'review_without_crop': str(review_canvas_without_crop),
        'elapsed_time_seconds': time.time() - start_time
    }

    # Save metadata to JSON-like file
    metadata_path = out_dir / f"metadata_{mode}.txt"
    with open(metadata_path, 'w', encoding='utf-8') as f:
        for key, value in metadata.items():
            f.write(f"{key}: {value}\n")

    # Return the two canvas paths for convenience
    return {
    'with_crop': str(review_canvas_with_crop),
    'without_crop': str(review_canvas_without_crop),
    'metadata_file': str(metadata_path)
}

# Register the tool for global use if needed
def register(registry):
    registry.add_tool('panel_pair', 'Generate two canvases from frame', {
        'type': 'object', 'properties': {
            'frame': {'type': 'string'},
            'mode': {'type': 'string', 'enum': ['caption', 'chart', 'map']},
            'out_dir': {'type': 'string'}
        }
    }, panel_pair)
