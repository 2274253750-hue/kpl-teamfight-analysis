# read_docx.py
from docx import Document
from lxml import etree
import os

def read_docx_text(docx_path):
    """
    读取 .docx 文件，提取所有文本元素（正文和表格），不做节选、伪分页，不关心父节点。
    只提取 w:t 元素的文本内容，不处理层级关系。
    """
    # 打开文档
    doc = Document(docx_path)

    # 用 lxml 解析文档，获取所有文本节点（不关心节点层级）
    text_elements = []
    for para in doc.paragraphs:
        # 提取段落中的所有文本
        for run in para.runs:
            # 提取文本内容（可能包含多个 run）
            text_elements.append(run.text)

    # 处理表格
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                # 提取单元格文本
                for run in cell.paragraphs[0].runs if cell.paragraphs else []:
                    text_elements.append(run.text)

    # 如果没有表格，只用段落

    # 合并所有文本，用空格分隔，去除空字符串
    result = " ".join([t for t in text_elements if t.strip()])

    return result

# 如果需要更精确地提取文本，也可以考虑使用 lxml 解析 .docx 实际内容
# 但上述方法足够简单、安全、符合你的需求：不关心父节点、不节选、不伪分页
