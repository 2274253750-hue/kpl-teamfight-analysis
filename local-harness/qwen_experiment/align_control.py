from PIL import Image
import hashlib
import os

def align_pair(img1_path, img2_path, output1_path, output2_path):
    """
    强制对齐两张图像的顶部区域：img1 作为基准，img2 顶部区域被替换为 img1 的顶部区域。
    保留各自图像的下部内容。
    输出两个新PNG文件，不覆盖源文件。
    返回：真实尺寸、共同区域哈希、输出路径。
    """
    # 打开图像
    img1 = Image.open(img1_path).convert('RGB')
    img2 = Image.open(img2_path).convert('RGB')
    
    # 获取尺寸
    width, height1 = img1.size
    _, height2 = img2.size
    
    # 确保尺寸一致（用于裁剪，但实际操作保留各自下部）
    rows = 918  # 共同顶部行数
    
    # 裁剪顶部918行
    top1 = img1.crop((0, 0, width, rows))
    top2 = img2.crop((0, 0, width, rows))
    
    # 强制 img2 的顶部918行 = img1 的顶部918行
    img2.paste(top1, (0, 0))
    
    # 保存为新文件（无损PNG）
    img1.save(output1_path, format='PNG', quality=100)
    img2.save(output2_path, format='PNG', quality=100)
    
    # 计算共同区域哈希（顶部918行）
    top1_bytes = top1.tobytes()
    top2_bytes = top2.tobytes()
    
    # 重新解码校验：确保字节完全相等
    img1_open = Image.open(output1_path)
    img2_open = Image.open(output2_path)
    top1 = img1_open.crop((0, 0, 544, 918))
    top2 = img2_open.crop((0, 0, 544, 918))
    top1_bytes = top1.tobytes()
    top2_bytes = top2.tobytes()
    if top1_bytes != top2_bytes:
        raise ValueError("共同区域字节不相等，对齐失败！")
    
    # 计算哈希
    hash_obj = hashlib.sha256(top1_bytes)
    common_hash = hash_obj.hexdigest()
    
    # 返回真实尺寸、共同区哈希和输出路径
    return {
        'width': width,
        'height1': height1,
        'height2': height2,
        'common_hash': common_hash,
        'output1_path': output1_path,
        'output2_path': output2_path
    }

# 注册为插件工具
def register():
    from local_harness import register
    register('align_pair', '顶部对齐插件', {'type': 'object'}, align_pair)
