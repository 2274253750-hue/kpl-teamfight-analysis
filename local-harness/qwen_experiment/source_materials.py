import json

from qwen_experiment.read_docx import read_docx_text
from qwen_experiment.read_pdf import read_pdf_page


def register(registry):
    # 读取制作要求全文
    def read_make_requirements():
        doc_path = "../KPL官播关键团战可视化制作提示词.docx"
        text = read_docx_text(doc_path)
        return json.dumps({"text": text})
    
    registry.add_tool(
        name="read_make_requirements",
        description="读取制作要求全文",
        parameters={
            "type": "object",
            "properties": {"text": {"type": "string", "description": "制作要求全文内容"}},
            "required": ["text"],
            "additionalProperties": False,
        },
        handler=read_make_requirements
    )
    
    # 读取指标简表全文
    def read_metrics_table():
        pdf_path = "../KPL官播局势分析指标简表.pdf"
        text = read_pdf_page(pdf_path, 1)
        return json.dumps({"text": text})
    
    registry.add_tool(
        name="read_metrics_table",
        description="读取指标简表全文",
        parameters={
            "type": "object",
            "properties": {"text": {"type": "string", "description": "指标简表全文内容"}},
            "required": ["text"],
            "additionalProperties": False,
        },
        handler=read_metrics_table
    )
