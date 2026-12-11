from PIL import Image
import hashlib

def crop(image_path, box, dest):
    # 读取图片
    img = Image.open(image_path)
    
    # 解析box: [left, top, right, bottom]
    left, top, right, bottom = box
    # 确保坐标有效
    if left >= right or top >= bottom:
        raise ValueError("Invalid box coordinates")
    
    # 裁切原图
    cropped = img.crop((left, top, right, bottom))
    
    # 等比放大3倍，使用LANCZOS
    scaled = cropped.resize((cropped.width * 3, cropped.height * 3), Image.LANCZOS)
    
    # 保存为无损PNG
    scaled.save(dest, "PNG", compress_level=0)
    
    # 计算SHA256
    with open(image_path, "rb") as f:
        sha_before = hashlib.sha256(f.read()).hexdigest()
    
    with open(dest, "rb") as f:
        sha_after = hashlib.sha256(f.read()).hexdigest()
    
    # 返回元数据
    return {
        "sha_before": sha_before,
        "sha_after": sha_after,
        "box": box
    }
