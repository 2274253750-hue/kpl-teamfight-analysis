from kpl_lab.grade_original import grade_original

def compact_grade(model, image, out, ops, times, blind, ocr, facts, prompt):
    prompt = f"实际 times: {times}, blind[:200]: {blind[:200]}, ocr[:200]: {ocr[:200]}, facts: {facts}, 指令: {prompt}"
    return grade_original(model, prompt, ops, image, out)
