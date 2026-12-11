# local-harness/env_report.py
import sys
import hashlib
import os
import platform
import subprocess
from typing import Dict, Any, Optional

def get_python_version() -> str:
    """获取当前 Python 版本"""
    return sys.version.split("\n")[0]

def get_package_version(package_name: str) -> Optional[str]:
    """获取指定包的版本，若不存在则返回 None"""
    try:
        import importlib.metadata
        return importlib.metadata.version(package_name)
    except Exception:
        return None

def get_ffmpeg_sha256(ffmpeg_path: str) -> Optional[str]:
    """计算指定 FFmpeg 可执行文件的 SHA-256"""
    if not os.path.exists(ffmpeg_path):
        return None
    with open(ffmpeg_path, 'rb') as f:
        sha256 = hashlib.sha256()
        while chunk := f.read(4096):
            sha256.update(chunk)
        return sha256.hexdigest()

def get_ffmpeg_version(ffmpeg_path: str) -> Optional[str]:
    """获取 FFmpeg 版本信息"""
    if not os.path.exists(ffmpeg_path):
        return None
    try:
        result = subprocess.run([ffmpeg_path, "-version"], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            # 提取第一行版本信息
            lines = result.stdout.splitlines()
            if len(lines) > 0:
                return lines[0].strip()
        return None
    except Exception:
        return None

def main():
    """生成只读环境登记报告"""
    report: Dict[str, Any] = {
        "python_version": get_python_version(),
        "packages": {},
        "ffmpeg": {
            "path": None,
            "sha256": None,
            "version": None
        }
    }

    # 检查并记录已安装的包
    for pkg in ["Pillow", "python-docx", "pypdf"]:
        version = get_package_version(pkg)
        report["packages"][pkg] = version

    # 检查本地 FFmpeg
    ffmpeg_base = "../_work/btools/imageio_ffmpeg/binaries"
    if os.path.exists(ffmpeg_base):
        # 检测目录内所有可执行文件，优先使用第一个（假设模型名对应第一个）
        ffmpeg_files = [f for f in os.listdir(ffmpeg_base) if os.path.isfile(os.path.join(ffmpeg_base, f)) and f.lower().endswith(('.exe', '.bin'))]
        if ffmpeg_files:
            ffmpeg_path = os.path.join(ffmpeg_base, ffmpeg_files[0])
            report["ffmpeg"]["path"] = ffmpeg_path
            report["ffmpeg"]["sha256"] = get_ffmpeg_sha256(ffmpeg_path)
            report["ffmpeg"]["version"] = get_ffmpeg_version(ffmpeg_path)

    # 输出报告
    print("=== 环境登记报告 ===")
    print(f"Python 版本: {report['python_version']}")
    print("已安装包:")
    for pkg, ver in report["packages"].items():
        status = "存在" if ver else "缺失"
        print(f"  {pkg}: {ver if ver else '未安装'} ({status})")
    print("FFmpeg 信息:")
    print(f"  路径: {report['ffmpeg']['path'] or '未找到'}")
    print(f"  SHA-256: {report['ffmpeg']['sha256'] or '未计算'}")
    print(f"  版本: {report['ffmpeg']['version'] or '未获取'}")

if __name__ == "__main__":
    main()
