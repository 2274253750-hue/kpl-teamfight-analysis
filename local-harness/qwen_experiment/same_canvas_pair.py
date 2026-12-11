from PIL import Image
from pathlib import Path

def make_pair(source_jpg, top_height, out_dir):
    # Ensure output directory exists
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    
    # Open and decode the source JPG
    with Image.open(source_jpg) as img:
        # Validate that it's RGB
        if img.mode != 'RGB':
            raise ValueError("Source image must be RGB mode.")
        
        # Validate dimensions
        width, height = img.size
        if width <= 0 or height <= 0:
            raise ValueError("Source image dimensions must be positive.")
        
        # Save the whole image as watch.png
        watch_path = out_dir / "watch.png"
        img.save(watch_path, format="PNG")
        
        # Create text.png: identical except pixels below top_height are set to (128,128,128)
        text_img = img.copy()
        if top_height >= height:
            raise ValueError("top_height must be less than image height.")
        
        # Set pixels below top_height to neutral grey
        for y in range(top_height, height):
            for x in range(width):
                text_img.putpixel((x, y), (128, 128, 128))
        
        text_path = out_dir / "text.png"
        text_img.save(text_path, format="PNG")
        
        # Validate top-row equality (pixel-by-pixel comparison)
        watch_img = Image.open(watch_path)
        text_img = Image.open(text_path)
        
        # Ensure both images have the same dimensions and same top row
        if watch_img.size != text_img.size:
            raise ValueError("Watch and text images have different dimensions.")
        
        top_row_watch = watch_img.crop((0, 0, width, 1))
        top_row_text = text_img.crop((0, 0, width, 1))
        
        # Compare pixel-wise for top row
        for x in range(width):
            pixel_watch = top_row_watch.getpixel((x, 0))
            pixel_text = top_row_text.getpixel((x, 0))
            if pixel_watch != pixel_text:
                raise ValueError("Top rows of watch.png and text.png do not match.")
        
        return str(watch_path), str(text_path)
