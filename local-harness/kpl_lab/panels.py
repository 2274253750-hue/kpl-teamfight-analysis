import pathlib
import hashlib
from PIL import Image

def inspect_panel(image, mode, log_dir):
    path = pathlib.Path(image)
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {image}")
    log_dir = pathlib.Path(log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    img = Image.open(image)
    if img.size != (1920, 1080):
        raise ValueError("Image must be 1920x1080")
    crop_box = {'caption': (24, 878, 1370, 1056),
                'chart': (1392, 104, 1896, 388),
                'map': (1392, 402, 1896, 748)}[mode]
    cropped = img.crop(crop_box)
    save_path = log_dir / f"{path.stem}_{mode}.jpg"
    cropped.save(save_path)
    sha256 = hashlib.sha256(open(save_path, 'rb').read()).hexdigest()
    size = save_path.stat().st_size
    grayscale = cropped.convert('L')
    extrema = grayscale.getextrema()
    return str(save_path), sha256, size, extrema

def register(registry):
    registry.add_tool('inspect_panel', 'Crop actual export',
                      {'type': 'object', 'properties': {
                          'image': {'type': 'string'},
                          'mode': {'type': 'string'},
                          'log_dir': {'type': 'string'}}},
                      inspect_panel)
