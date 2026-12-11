# plugin.py

import os
import sys
from typing import Dict, Any, Optional
from PyPDF2 import PdfReader
from docx import Document
from pathlib import Path

# 如果在本地环境运行，确保路径可访问
sys.path.append(str(Path(__file__).parent))

def register(registry):
    registry.add_tool(
        name="read_docx_page",
        description="读取指定.docx文件的某一页内容（按页数索引）",
        parameters={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "docx文件的完整路径"
                },
                "page_number": {
                    "type": "integer",
                    "description": "页码（从1开始）"
                }
            },
            "required": ["file_path", "page_number"]
        },
        handler=read_docx_page
    )

    registry.add_tool(
        name="read_pdf_page",
        description="读取指定.pdf文件的某一页内容（按页数索引）",
        parameters={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "pdf文件的完整路径"
                },
                "page_number": {
                    "type": "integer",
                    "description": "页码（从1开始）"
                }
            },
            "required": ["file_path", "page_number"]
        },
        handler=read_pdf_page
    )

def read_docx_page(file_path: str, page_number: int) -> Dict[str, Any]:
    try:
        doc = Document(file_path)
        if page_number < 1 or page_number > len(doc.pages):
            raise IndexError(f"Page {page_number} does not exist in the document.")
        page_content = "\n".join([para.text for para in doc.paragraphs])
        return {
            "page_number": page_number,
            "content": page_content,
            "file": os.path.basename(file_path)
        }
    except Exception as e:
        return {
            "error": str(e),
            "file": os.path.basename(file_path)
        }

def read_pdf_page(file_path: str, page_number: int) -> Dict[str, Any]:
    try:
        reader = PdfReader(file_path)
        if page_number < 1 or page_number > len(reader.pages):
            raise IndexError(f"Page {page_number} does not exist in the document.")
        page_content = reader.pages[page_number - 1].extract_text()
        return {
            "page_number": page_number,
            "content": page_content,
            "file": os.path.basename(file_path)
        }
    except Exception as e:
        return {
            "error": str(e),
            "file": os.path.basename(file_path)
        }
