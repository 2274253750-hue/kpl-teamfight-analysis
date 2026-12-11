import csv
import sys
from pathlib import Path
import json

from qwen_experiment.disputed_values import disputed_values

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('input', type=str, help='Path to the audit TSV file')
    args = parser.parse_args()

    with open(args.input, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f, delimiter='\t')
        writer = csv.writer(sys.stdout, delimiter='\t', lineterminator='\n')

        # Write header
        writer.writerow([
            'config', 'size', 'mode', 'n', 'item',
            'opportunity', 'criterion', 'rating_4', 'evidence_4', 'rating_8', 'evidence_8', 'image'
        ])

        cards = json.load(open('../_work/grading/cards.json'))
        for row in reader:
            if row['4b_valid'] == 'True' and row['8b_valid'] == 'True':
                image_path = Path(row['image'])
                judgement_4 = json.load(open(image_path.parent / 'judgement.json' / '4' / 'judgement.json'))
                judgement_8 = json.load(open(image_path.parent / 'judgement.json' / '8' / 'judgement.json'))
                criteria = cards[row['n']]['film_opportunities'][row['item']]
                for opp, crit, r4, e4, r8, e8 in disputed_values(criteria, judgement_4, judgement_8):
                    writer.writerow([
                        row['config'], row['size'], row['mode'], row['n'], row['item'],
                        opp, crit, r4, e4, r8, e8, row['image']
                    ])

if __name__ == '__main__':
    main()
