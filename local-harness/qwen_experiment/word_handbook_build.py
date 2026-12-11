from qwen_experiment.word_handbook_style import new_doc
from qwen_experiment.word_handbook_table import add_rows

def build_doc(pages, output):
    doc = new_doc()
    for i, page in enumerate(pages):
        if i > 0:
            doc.add_page_break()
        title = doc.add_heading(page['title'], level=1)
        lead = doc.add_paragraph(page['lead'])
        add_rows(doc, page['rows'])
        from qwen_experiment.word_handbook_photos import add_evidence
        add_evidence(doc, page.get('photos', []))
        for note in page['notes']:
            doc.add_paragraph(note)
    doc.save(output)
    return str(output)
