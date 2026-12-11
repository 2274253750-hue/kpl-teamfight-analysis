# local_harness_readonly_context.py

"""A read-only context tool that loads and returns the content of a specified file."""

import os
import json
from typing import Optional, Dict, Any

def read_file_content(file_path: str) -> str:
    """
    Read the content of a file at the given path.
    
    Args:
        file_path (str): Path to the file to read.
        
    Returns:
        str: The content of the file.
        
    Raises:
        FileNotFoundError: If the file does not exist.
        PermissionError: If there is a permission issue.
        UnicodeDecodeError: If the file cannot be decoded.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    if not os.path.isfile(file_path):
        raise ValueError(f"Path is not a file: {file_path}")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except PermissionError as e:
        raise PermissionError(f"Permission denied when reading {file_path}: {e}")
    except UnicodeDecodeError as e:
        raise UnicodeDecodeError(f"Unable to decode {file_path}: {e}")

def read_file_metadata(file_path: str) -> Dict[str, Any]:
    """
    Read basic metadata of a file, including size and modification time.
    
    Args:
        file_path (str): Path to the file.
        
    Returns:
        dict: Metadata about the file.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    if not os.path.isfile(file_path):
        raise ValueError(f"Path is not a file: {file_path}")
    
    import os
    import time
    
    stat_info = os.stat(file_path)
    return {
        "size_bytes": stat_info.st_size,
        "modified_time": stat_info.st_mtime,
        "modified_time_human": time.ctime(stat_info.st_mtime),
        "file_path": file_path
    }

def register(registry):
    """Register the read-only file tool with the local_harness registry."""
    
    registry.add_tool(
        name="read_file_content",
        description="读取指定路径文件的全部内容，仅支持文本文件。",
        parameters={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "要读取的文件的绝对路径。路径必须在当前项目或用户指定的素材目录内。",
                    "example": "/path/to/your/file.txt"
                }
            },
            "required": ["file_path"],
            "additionalProperties": False,
        },
        handler=read_file_content,
        # Optional: Add metadata tool if needed
        # metadata=read_file_metadata,
    )

    registry.add_tool(
        name="read_file_metadata",
        description="读取指定路径文件的基本元数据（大小、修改时间等）。",
        parameters={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "要读取元数据的文件的绝对路径。",
                    "example": "/path/to/your/file.txt"
                }
            },
            "required": ["file_path"],
            "additionalProperties": False,
        },
        handler=read_file_metadata,
    )
