from kpl_lab.judge_vision import ask_images
def grade_original(model, prompt, ops, shared_image, out_dir):
    prompt_with_ops = prompt + "\n" + "\n".join([f"({i+1}) {op}" for i, op in enumerate(ops)])
    result = ask_images(model, prompt_with_ops, [str(shared_image)], str(out_dir))
    import json
    data = json.loads(result)
    ratings = data.get("ratings", [])
    evidence = data.get("evidence", [])
    if len(ratings) != len(ops) or len(evidence) != len(ops):
        raise ValueError("ratings and evidence must have same length as ops")
    for r in ratings:
        if r not in [0, 0.5, 1, None]:
            raise ValueError("rating must be 0, 0.5, 1, or None")
    judgement_path = f"{out_dir}/judgement.json"
    with open(judgement_path, "w", encoding="utf-8") as f:
        json.dump({"ratings": ratings, "evidence": evidence}, f, ensure_ascii=False, indent=2)
    return {"ratings": ratings, "evidence": evidence}
