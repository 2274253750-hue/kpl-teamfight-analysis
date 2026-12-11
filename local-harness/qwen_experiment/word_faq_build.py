from qwen_experiment.word_handbook_style import new_doc
from qwen_experiment.word_handbook_table import add_rows
from qwen_experiment.word_handbook_photos import add_evidence
from qwen_experiment.word_faq_black import add_black

def build_faq(blocks, output):
    doc = new_doc()
    doc.core_properties.title = blocks[0][1]
    for kind, value in blocks:
        if kind == "title":
            doc.add_heading(value, 0)
        elif kind == "heading":
            doc.add_heading(value, 2)
        elif kind == "answer":
            p = doc.add_paragraph()
            run = p.add_run(value)
            run.bold = True
        elif kind == "p":
            doc.add_paragraph(value)
        elif kind == "source":
            doc.add_paragraph(value, style='Caption')
        elif kind == "table":
            add_rows(doc, value)
        elif kind == "photos":
            add_evidence(doc, value)
        elif kind == "black":
            add_black(doc, value)
        elif kind == "page":
            doc.add_page_break()
    doc.save(output)
    return str(output)
