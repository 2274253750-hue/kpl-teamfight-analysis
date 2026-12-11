"""An adapter to read fixed DOCX and PDF files and return limited text segments."""


def read_docx_text(doc_path: str) -> str:
    """Read DOCX text from a fixed path."""
    import qwen_experiment.read_docx
    text = qwen_experiment.read_docx.read_docx_text(doc_path)
    return text[:500]  # Limit to 500 chars


def read_pdf_page(path: str, page: int) -> str:
    """Read PDF page text from a fixed path."""
    import qwen_experiment.read_pdf
    text = qwen_experiment.read_pdf.read_pdf_page(path, page)
    return text[:500]  # Limit to 500 chars


def read_next_docx_segment(doc_path: str, start_idx: int = 0) -> str:
    """Read next segment from DOCX (for pagination)."""
    import qwen_experiment.read_docx
    text = qwen_experiment.read_docx.read_docx_text(doc_path)
    segments = text.split("\n\n")
    if len(segments) <= start_idx:
        return ""
    return segments[start_idx][:500]


def read_next_pdf_segment(path: str, page: int, start_idx: int = 0) -> str:
    """Read next segment from PDF (for pagination)."""
    import qwen_experiment.read_pdf
    text = qwen_experiment.read_pdf.read_pdf_page(path, page)
    segments = text.split("\n\n")
    if len(segments) <= start_idx:
        return ""
    return segments[start_idx][:500]


def register(registry):
    registry.add_tool(
        name="read_docx",
        description="读取固定路径的 DOCX 文件内容（最多500字符）。",
        parameters={
            "type": "object",
            "properties": {"doc_path": {"type": "string", "description": "文件路径，固定为：C:\\Users\\22742\\Desktop\\新建文件夹 (2)\\KPL官播关键团战可视化制作提示词.docx"}},
            "required": ["doc_path"],
            "additionalProperties": False,
        },
        handler=read_docx_text,
    )

    registry.add_tool(
        name="read_pdf_page",
        description="读取固定路径PDF的指定页面（最多500字符）。",
        parameters={
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "文件路径，固定为：C:\\Users\\22742\\Desktop\\新建文件夹 (2)\\KPL官播局势分析指标简表.pdf"},
                "page": {"type": "integer", "description": "页码，仅支持1页"}
            },
            "required": ["path", "page"],
            "additionalProperties": False,
        },
        handler=read_pdf_page,
    )

    registry.add_tool(
        name="read_next_docx_segment",
        description="读取DOCX文件的下一个文本段落（最多500字符）。",
        parameters={
            "type": "object",
            "properties": {
                "doc_path": {"type": "string", "description": "文件路径，固定为：C:\\Users\\22742\\Desktop\\新建文件夹 (2)\\KPL官播关键团战可视化制作提示词.docx"},
                "start_idx": {"type": "integer", "description": "从第几个段落开始读取，默认0"}
            },
            "required": ["doc_path"],
            "additionalProperties": False,
        },
        handler=read_next_docx_segment,
    )

    registry.add_tool(
        name="read_next_pdf_segment",
        description="读取PDF文件的下一个文本段落（最多500字符）。",
        parameters={
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "文件路径，固定为：C:\\Users\\22742\\Desktop\\新建文件夹 (2)\\KPL官播局势分析指标简表.pdf"},
                "page": {"type": "integer", "description": "页码，仅支持1页"},
                "start_idx": {"type": "integer", "description": "从第几个段落开始读取，默认0"}
            },
            "required": ["path", "page"],
            "additionalProperties": False,
        },
        handler=read_next_pdf_segment,
    )
