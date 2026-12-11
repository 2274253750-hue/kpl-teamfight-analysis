from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

def new_doc():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.left_margin = Cm(2)
    section.right_margin = Cm(2)
    section.page_height = Cm(29.7)
    doc.styles['Normal'].font.size = Pt(11)
    footer = doc.sections[0].footer.paragraphs[0]
    footer.text = "KPL 可视化构建实验"
    return doc
