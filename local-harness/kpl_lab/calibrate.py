import argparse
import hashlib
import os
import shutil
from pathlib import Path
from PIL import Image
import local_harness

def main():
    parser = argparse.ArgumentParser(description="Calibrate image by creating black reference and copying original.")
    parser.add_argument('input_file', type=str, help="Path to the input image file")
    parser.add_argument('output_dir', type=str, help="Output directory for black.jpg and real.jpg")
    args = parser.parse_args()

    if len(args.input_file) < 1 or len(args.output_dir) < 1:
        raise ValueError("Arguments must be non-empty.")

    input_path = Path(args.input_file)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if not input_path.exists():
        raise FileNotFoundError(f"Input file {input_path} does not exist.")

    # Read the original image
    with Image.open(input_path) as img:
        if img.mode != 'RGB':
            raise ValueError("Input image must be in RGB mode.")

        # Create black image with same dimensions and mode
        black_img = Image.new('RGB', img.size, (0, 0, 0))
        black_img.save(output_dir / 'black.jpg', 'JPEG')

        # Validate black image: should have extrema (0, 0) for all channels
        with Image.open(output_dir / 'black.jpg') as black_check:
            r, g, b = black_check.split()
            r_min, r_max = r.getextrema()
            g_min, g_max = g.getextrema()
            b_min, b_max = b.getextrema()
            if not ((r_min == 0 and r_max == 0) and (g_min == 0 and g_max == 0) and (b_min == 0 and b_max == 0)):
                raise ValueError("Black image has non-zero pixel values.")

        # Copy original image as real.jpg (read-only, do not modify)
        real_path = output_dir / 'real.jpg'
        shutil.copy2(input_path, real_path)

        # Create manifest.json with SHA256, size, and black image validation
        manifest_data = {
            "real_sha256": hashlib.sha256(open(real_path, 'rb').read()).hexdigest(),
            "real_size": os.path.getsize(real_path),
            "black_sha256": hashlib.sha256(open(output_dir / 'black.jpg', 'rb').read()).hexdigest(),
            "black_size": os.path.getsize(output_dir / 'black.jpg'),
            "black_valid": True
        }

        manifest_path = output_dir / 'manifest.json'
        with open(manifest_path, 'w') as f:
            import json
            json.dump(manifest_data, f, indent=2)

        print(f"Calibration complete. Files saved to {output_dir}")

def register_tool():
    local_harness.Registry.add_tool(
        name="calibrate",
        description="Calibrate image by generating a black reference and copying original.",
        parameters={
            "input_file": {"type": "string", "description": "Path to the input image file."},
            "output_dir": {"type": "string", "description": "Output directory for black.jpg and real.jpg."}
        },
        handler=main
    )

if __name__ == '__main__':
    register_tool()
    main()
