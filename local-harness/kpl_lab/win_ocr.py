from pathlib import Path
import subprocess
import json

def transcribe(image_path):
    try:
        # 确保路径是绝对路径
        image_path = str(Path(image_path).resolve())
        # 构建 PowerShell 脚本路径
        script_path = str(Path(__file__).with_name('win_ocr.ps1'))
        
        # 执行 PowerShell 脚本
        result = subprocess.run([
            'powershell.exe',
            '-NoProfile',
            '-NonInteractive',
            '-File',
            script_path,
            '-ImagePath',
            image_path
        ], 
        capture_output=True, 
        encoding='utf-8-sig', 
        errors='replace', 
        check=True)
        
        # 解析输出
        return json.loads(result.stdout)
    except subprocess.CalledProcessError as e:
        # 如果执行失败，抛出异常
        raise Exception(f"OCR 失败: {e.stderr.decode('utf-8-sig', errors='replace')}")
    except json.JSONDecodeError as e:
        # 如果 JSON 解析失败，抛出异常
        raise Exception(f"JSON 解析失败: {e}")
    except Exception as e:
        # 其他异常
        raise Exception(f"未知错误: {e}")

# 注册工具
def register(r):
    r.add_tool('windows_ocr', '独立转录原像素', {'type': 'object'}, transcribe)
