# -*- coding: utf-8 -*-
import fitz  # PyMuPDF

def read_pdf_page(path, page):
    """
    读取PDF文件指定页面的文本内容
    :param path: PDF文件路径
    :param page: 页码，从1开始
    :return: 该页的文本内容（str）
    """
    # 打开PDF文件
    doc = fitz.open(path)
    
    # 检查页码是否有效
    if page < 1 or page > doc.page_count:
        raise ValueError(f"Page {page} out of range [1, {doc.page_count}]")
    
    # 获取指定页面
    page_obj = doc[page - 1]  # 从0开始索引，所以减1
    
    # 读取文本
    text = page_obj.get_text()
    
    # 关闭文档
    doc.close()
    
    return text

# 测试命令（在终端中运行）
if __name__ == "__main__":
    # 测试路径
    pdf_path = "../KPL官播局势分析指标简表.pdf"
    
    # 测试读取第1页
    print("第1页文本：")
    print(read_pdf_page(pdf_path, 1))
    
    # 测试读取第2页
    print("\n第2页文本：")
    print(read_pdf_page(pdf_path, 2))
    
    # 测试读取第3页
    print("\n第3页文本：")
    print(read_pdf_page(pdf_path, 3))
    
    # 测试错误页码
    try:
        print("\n错误页码测试（第100页）：")
        read_pdf_page(pdf_path, 100)
    except ValueError as e:
        print(f"错误：{e}")
