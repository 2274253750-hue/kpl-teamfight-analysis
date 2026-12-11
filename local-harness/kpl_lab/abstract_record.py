def abstract_record(w):
    pairs = []
    for word, pos_list in w["abstract_inverted_index"].items():
        for pos in pos_list:
            pairs.append((pos, word))
    pairs.sort()
    abstract = ' '.join(word for pos, word in pairs)
    return {"title": None, "doi": None, "abstract": abstract}
