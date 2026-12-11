from kpl_lab.select_texts import select_texts
from kpl_lab.field_text import field_text
def source_fields(rows):
    clock_words = select_texts(rows, 595, 690, 22, 60)
    left = field_text(rows, 455, 599, 20, 60)
    right = field_text(rows, 685, 810, 20, 60)
    return {'clock_words': clock_words, 'left': left, 'right': right}
