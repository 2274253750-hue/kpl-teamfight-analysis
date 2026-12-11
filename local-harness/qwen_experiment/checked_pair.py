def checked_pair(sheet_a, sheet_b, count):
    try:
        from qwen_experiment.audit_report import report
        from qwen_experiment.joint_marks import joint
        from qwen_experiment.joint_count import summarize_joint
    except ImportError:
        return None
    img_a = f"{sheet_a}/combined.jpg"
    img_b = f"{sheet_b}/combined.jpg"
    tab_a = f"{sheet_a}/judgement.json"
    tab_b = f"{sheet_b}/judgement.json"
    if count == 0 or not all([img_a, img_b, tab_a, tab_b]):
        return None
    if not all(report(img_a, count) and report(img_b, count)):
        return None
    joint_table = joint(tab_a, tab_b)
    return summarize_joint(joint_table)
