def add_rows(doc, rows):
    if not rows:
        return
    table = doc.add_table(rows=0, cols=len(rows[0]))
    table.style = 'Light Shading Accent 1'
    for row in rows:
        table.add_row()
    for i, row in enumerate(rows):
        for j, cell_value in enumerate(row):
            table.cell(i, j).text = cell_value
    for i, row in enumerate(rows[0]):
        if i < len(rows[0]) and i < len(table.rows):
            for cell in table.rows[0].cells:
                for run in cell.paragraphs[0].runs:
                    run.bold = True
