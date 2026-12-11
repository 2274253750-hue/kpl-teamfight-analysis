from pathlib import Path
import json

from qwen_experiment.dispute_frames import frames_for
from qwen_experiment.dispute_source import source_for
from qwen_experiment.opportunity_text import opportunity_text


def inputs(row):
    n = row['n']
    if n not in {'01', '02', '03', '07', '08', '09'}:
        raise ValueError(f"Invalid n: {n}")

    qa_dir = next((d for d in Path(row['image']).parents if d.name == 'score_qa'), None)
    if qa_dir is None:
        raise FileNotFoundError("No 'score_qa' directory found in parent path")

    card = json.loads(Path('../_work/grading/cards.json').read_text(encoding='utf-8-sig'))[n]

    item = row['item']
    opportunity = int(row['opportunity']) - 1
    if opportunity < 0:
        raise IndexError("Opportunity index out of bounds")
    criterion = opportunity_text(card, item, opportunity)
    if criterion != row['criterion']:
        raise ValueError(f"Criterion mismatch: expected {criterion}, got {row['criterion']}")

    return {
        'criterion': criterion,
        'frames': frames_for(n, item, qa_dir),
        'source': source_for(card)
    }
