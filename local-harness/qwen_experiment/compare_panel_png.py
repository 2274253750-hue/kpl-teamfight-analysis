import os
from PIL import Image, ImageDraw

def compose(full_frame, crop_or_none, dest):
    # Load the full frame and crop image (if any)
    frame = Image.open(full_frame).convert('RGB')
    crop_img = None
    if crop_or_none:
        crop_img = Image.open(crop_or_none).convert('RGB')

    # Create canvas with deep gray background
    canvas = Image.new('RGB', (768, 560), color=(70, 70, 70))

    # Resize and paste the full frame at the top (0,0)
    frame.thumbnail((768, 432))
    canvas.paste(frame, (0, 0))

    # If crop image exists, resize it and paste it at the bottom
    if crop_img:
        crop_img.thumbnail((768, 128))
        crop_width, crop_height = crop_img.size
        offset = (768 - crop_width) // 2
        canvas.paste(crop_img, (offset, 432))

    # Save as PNG (lossless) to preserve top section integrity
    canvas.save(dest, 'PNG')

    return dest

def register(r):
    r.add_tool('review_canvas', 'Fixed budget frame with optional crop', {'type': 'object'}, compose)
