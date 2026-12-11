from pathlib import Path
def frozen_words(rules_path, label):
    with open(rules_path, encoding='utf-8-sig') as f:
        lines = [x for x in f.read().splitlines() if x.strip()]
        match = next(x for x in lines if x.split(maxsplit=1)[0] == label)
        pure_line = next(x for x in lines if '纯有无项取' in x)
        return match, pure_line
