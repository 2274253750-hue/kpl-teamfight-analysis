from kpl_lab.amount_word import amount_word

def first_amount(texts):
    for text in texts:
        if amount_word(text):
            return text
    return None
