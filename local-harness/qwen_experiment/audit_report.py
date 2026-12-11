from pathlib import Path
from qwen_experiment.audit_sheet import audit_sheet

def report(image, count):
    return (
        audit_sheet(Path(image).parent, '4', count),
        audit_sheet(Path(image).parent, '8', count)
    )
