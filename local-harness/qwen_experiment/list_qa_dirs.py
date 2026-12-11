from sys import argv
from pathlib import Path

for root in argv[1:]:
    for qa in sorted(Path(root).glob('*/*/*/score_qa/qa.json')):
        print(qa.parent.parent)
