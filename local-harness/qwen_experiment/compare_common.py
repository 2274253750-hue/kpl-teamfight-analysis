import hashlib
from PIL import Image
import io

def compare_common(r):
    def handler(data):
        # 假设 data 包含两个图像路径或文件对象，以及共同区域高度
        # 例如: data = {"image1": "path/to/image1.png", "image2": "path/to/image2.png", "height": 100}
        img1_path = data.get("image1")
        img2_path = data.get("image2")
        common_height = data.get("height")

        if not img1_path or not img2_path or common_height is None:
            return {
                "error": "Missing required keys: image1, image2, height"
            }

        try:
            # 打开图像（只读）
            with Image.open(img1_path) as img1, Image.open(img2_path) as img2:
                # 获取原始尺寸
                width1, height1 = img1.size
                width2, height2 = img2.size

                # 如果尺寸不同，记录事实但不缩放
                if width1 != width2 or height1 != height2:
                    return {
                        "same_dimensions": False,
                        "image1_size": (width1, height1),
                        "image2_size": (width2, height2),
                        "common_sha1": None,
                        "common_sha2": None,
                        "same_content": None
                    }

                # 确保共同区域在图像内（不越界）
                if common_height > height1 or common_height > height2:
                    return {
                        "same_dimensions": True,
                        "image1_size": (width1, height1),
                        "image2_size": (width2, height2),
                        "common_sha1": None,
                        "common_sha2": None,
                        "same_content": False,
                        "error": "Common height exceeds image height"
                    }

                # 剪裁共同区域
                region1 = img1.crop((0, 0, width1, common_height))
                region2 = img2.crop((0, 0, width2, common_height))

                # 转为 RGB 模式并获取字节数据
                region1 = region1.convert("RGB")
                region2 = region2.convert("RGB")

                # 读取解码后的 RGB 字节
                byte1 = io.BytesIO()
                region1.save(byte1, format='PNG')  # 使用 PNG 保证无损
                byte1.seek(0)

                byte2 = io.BytesIO()
                region2.save(byte2, format='PNG')
                byte2.seek(0)

                # 计算 SHA256
                sha1 = hashlib.sha256(byte1.read()).hexdigest()
                sha2 = hashlib.sha256(byte2.read()).hexdigest()

                # 比较内容是否相同
                same_content = sha1 == sha2

                return {
                    "same_dimensions": True,
                    "image1_size": (width1, height1),
                    "image2_size": (width2, height2),
                    "common_sha1": sha1,
                    "common_sha2": sha2,
                    "same_content": same_content
                }

        except Exception as e:
            return {
                "error": str(e)
            }

    # 注册工具
    r.add_tool('compare_common', 'Compare common height region of two images', {'type': 'object'}, handler)
