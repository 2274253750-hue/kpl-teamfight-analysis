from qwen_experiment.identify_sheet import identify_sheet
from qwen_experiment.audit_report import report
import qwen_experiment

def inspect_image(image, cards):
    n, label = qwen_experiment.identify_sheet.identify_sheet(str(image))
    count = len(cards[n]['film_opportunities'][label])
    left, right = report(image, count)
    return (image, n, label, count, left, right)
