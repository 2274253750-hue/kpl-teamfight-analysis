from PIL import Image
import hashlib

def frame_probe(image):
    img = Image.open(image)
    sha256 = hashlib.sha256(open(image, 'rb').read()).hexdigest()
    width, height = img.size
    if width != 1920 or height != 1080:
        raise ValueError("Image must be 1920x1080")
    px = img.load()
    gap_bottom = px[700, 870]
    gap_right = px[1380, 550]
    return {"sha256": sha256, "width": width, "height": height, "gap_bottom": gap_bottom, "gap_right": gap_right}
