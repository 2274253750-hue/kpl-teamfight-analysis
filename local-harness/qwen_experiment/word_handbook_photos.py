from docx.shared import Cm

def add_evidence(doc, photos):
    if not photos:
        return
    table = doc.add_table(rows=1, cols=2)
    row = table.rows[0]
    row.cells[0].text = photos[0][0]
    row.cells[1].text = photos[1][0]
    p = row.cells[0].add_paragraph()
    run = p.add_run()
    run.add_picture(photos[0][1], width=Cm(7))
    p = row.cells[1].add_paragraph()
    run = p.add_run()
    run.add_picture(photos[1][1], width=Cm(7))
