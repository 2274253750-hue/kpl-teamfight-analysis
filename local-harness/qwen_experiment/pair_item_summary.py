import qwen_experiment.checked_table
import qwen_experiment.joint_marks
import qwen_experiment.joint_count

def summary_for_pair(sa, sb, count):
    a_path = qwen_experiment.checked_table.check(sa, count)
    b_path = qwen_experiment.checked_table.check(sb, count)
    if a_path is None or b_path is None:
        return None
    rows = qwen_experiment.joint_marks.joint(a_path, b_path)
    if len(rows) != count:
        return None
    return qwen_experiment.joint_count.summarize_joint(rows)
