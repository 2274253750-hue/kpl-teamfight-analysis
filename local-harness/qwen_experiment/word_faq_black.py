from docx.shared import Cm

def add_black(doc, value):
    table = doc.add_table(rows=1, cols=2)
    left, right = table.rows[0].cells

    left.add_paragraph(value['caption'])
    left.add_paragraph().add_run().add_picture(value['image'], width=Cm(7))

    right.add_paragraph(value['heading'])
    right.add_paragraph(value['ratings'])
    right.add_paragraph(value['quote'])
