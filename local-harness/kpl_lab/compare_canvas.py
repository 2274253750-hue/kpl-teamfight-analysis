import os
from PIL import Image, ImageDraw

def compose(full_frame, crop_or_none, dest):
    canvas = Image.new('RGB', (768, 560), color=(70, 70, 70))  # deep gray
    frame = Image.open(full_frame).convert('RGB')
    frame.thumbnail((768, 432))
    canvas.paste(frame, (0, 0))
    if crop_or_none:
        crop = Image.open(crop_or_none).convert('RGB')
        crop.thumbnail((768, 128))
        crop_width, crop_height = crop.size
        offset = (768 - crop_width) // 2
        canvas.paste(crop, (offset, 432))
    canvas.save(dest, 'JPEG', quality=90)
    return dest

def register(r):
    r.add_tool('review_canvas', 'Fixed budget frame with optional crop', {'type': 'object'}, compose)
