import hashlib
from PIL import Image
import os

def compose(source_path, output_path):
    """
    生成一个全灰图，尺寸与源图一致，返回其 sha256 哈希值。
    """
    # 检查源文件是否存在
    if not os.path.exists(source_path):
        raise ValueError(f"Source file not found: {source_path}")

    # 打开图像并获取原始尺寸（使用 Pillow）
    with Image.open(source_path) as img:
        width, height = img.size

    # 创建灰度图像（全灰，值为128）
    # 使用 mode='L' 表示灰度模式，颜色值范围是0~255
    gray_img = Image.new('L', (width, height), color=128)

    # 保存到 output_path
    gray_img.save(output_path, format='PNG')

    # 重新打开以确认是否全灰且尺寸一致
    with Image.open(output_path) as check_img:
        check_width, check_height = check_img.size
        if check_width != width or check_height != height:
            raise ValueError(f"Output dimensions mismatch: expected ({width}, {height}), got ({check_width}, {check_height})")
        
        # 确保是灰度图且全灰
        if check_img.mode != 'L':
            raise ValueError("Output must be grayscale (mode 'L')")

        # 检查是否全灰（逐像素）
        pixel_data = check_img.load()
        is_uniform = True
        for y in range(height):
            for x in range(width):
                if pixel_data[x, y] != 128:
                    is_uniform = False
                    break
            if not is_uniform:
                break

        if not is_uniform:
            raise ValueError("Output is not uniform gray (should be 128 for all pixels)")

    # 计算 sha256
    with open(output_path, 'rb') as f:
        sha256_hash = hashlib.sha256(f.read()).hexdigest()

    return sha256_hash


def register(r):
    r.add_tool('review_canvas', 'Fixed budget frame with optional crop', {'type': 'object'}, compose)
