import os
import hashlib
import cv2
from typing import Optional, Tuple
from PIL import Image
import numpy as np

def register(r):
    r.add_tool(
        name="local-harness",
        description="Generate a placeholder PNG for pixel budget comparison.",
        parameters={
            "source_path": {"type": "string", "description": "Path to the source frame."},
            "output_path": {"type": "string", "description": "Path to output the placeholder PNG."}
        },
        handler=handle_local_harness
    )

def handle_local_harness(args):
    source_path = args["source_path"]
    output_path = args["output_path"]
    
    # Ensure output path is writable and doesn't overwrite source
    if os.path.abspath(source_path) == os.path.abspath(output_path):
        raise ValueError("Output path cannot be the same as source path.")
    
    # Validate source file exists
    if not os.path.exists(source_path):
        raise FileNotFoundError(f"Source file not found: {source_path}")
    
    # Read image dimensions
    img = cv2.imread(source_path)
    if img is None:
        raise ValueError(f"Failed to read image from {source_path}")
    
    height, width = img.shape[:2]
    
    # Generate grayscale placeholder
    gray = np.full((height, width), 128, dtype=np.uint8)  # 128 = mid-gray
    gray_img = cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB)  # Convert to RGB for PNG
    
    # Save as PNG
    success = cv2.imwrite(output_path, gray_img)
    if not success:
        raise IOError(f"Failed to write placeholder image to {output_path}")
    
    # Verify dimensions and grayscale content
    verify_img = cv2.imread(output_path)
    if verify_img.shape[:2] != (height, width):
        raise RuntimeError("Placeholder dimensions mismatch.")
    
    # Calculate SHA256 hash
    with open(output_path, "rb") as f:
        sha256_hash = hashlib.sha256(f.read()).hexdigest()
    
    # Return required metadata
    return {
        "file_path": output_path,
        "dimensions": {"width": width, "height": height},
        "sha256": sha256_hash
    }
