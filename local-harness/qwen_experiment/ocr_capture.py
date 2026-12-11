import os
import json
from local_harness import Registry

def read_ocr(image_path):
    # 暂赋 PYTHONPATH
    original_path = os.environ.get("PYTHONPATH", "")
    os.environ["PYTHONPATH"] = os.path.abspath("kpl_lab/ocr_vendor")
    
    # 注册并加载插件
    r = Registry()
    plugin = r.load_plugin('kpl_lab/rapidocr_tool.py', r)
    
    # 调用OCR
    result = plugin.invoke('rapidocr', {'image_path': str(image_path)})
    
    # 还原环境
    os.environ["PYTHONPATH"] = original_path
    
    return json.loads(result)
