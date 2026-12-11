import csv
import json
import os
import sys
from pathlib import Path
from typing import List, Tuple, Optional

from qwen_experiment.audit_report import report

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Extract disputed opportunities from local-harness grading data.")
    parser.add_argument('config_dir', nargs='+', help="Directories to scan for movie.mp4 files.")
    args = parser.parse_args()

    # Fixed card path regardless of config_dir
    cards_path = Path('../_work/grading/cards.json')
    if not cards_path.exists():
        print("Error: cards.json 不存在", file=sys.stderr)
        sys.exit(1)

    with open(cards_path, 'r', encoding='utf-8') as f:
        cards = json.load(f)

    # Prepare TSV output
    output = []
    writer = csv.writer(sys.stdout, delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_NONE, escapechar='\\')

    # Define headers
    headers = [
        'config', 'size', 'mode', 'n', 'item', 'opportunity', 'criterion',
        'rating_4', 'evidence_4', 'rating_8', 'evidence_8', 'image'
    ]
    writer.writerow(headers)

    # Process each config_dir
    for config_dir in args.config_dir:
        config_path = Path(config_dir)
        if not config_path.exists():
            continue

        # Scan for movie.mp4 files
        movie_paths = []
        for p in config_path.rglob('movie.mp4'):
            movie_paths.append(p)

        # For each movie.mp4, extract the corresponding card and opportunity
        for movie_path in movie_paths:
            try:
                # Extract parent dir, n from parent
                parent = movie_path.parent
                n = parent.name

                # Check if n is a valid card index
                card = None
                for item, card_dict in cards.items():
                    if item == n:
                        card = card_dict
                        break
                if not card:
                    continue

                # Get opportunities from card
                opportunities = card.get('film_opportunities', [])

                # For each opportunity, construct paths to grading data
                for i, opportunity in enumerate(opportunities, start=1):
                    criterion = opportunity.get('text', f'Opportunity {i}')

                    # Build path to score_qa image
                    score_qa_path = parent.parent / 'score_qa' / n / 'label' / 'sheet' / 'combined.jpg'
                    if not score_qa_path.exists():
                        continue

                    # Validate audit results
                    audit_4, audit_8 = report(score_qa_path, len(opportunities))

                    # Check if both audits are valid (non-null)
                    if not audit_4 or not audit_8:
                        continue

                    # Get judgement data for 4 and 8
                    judgement_4_path = parent / 'judgement.json'
                    judgement_8_path = parent / 'judgement.json'

                    rating_4 = None
                    evidence_4 = None
                    rating_8 = None
                    evidence_8 = None

                    if judgement_4_path.exists():
                        with open(judgement_4_path, 'r', encoding='utf-8') as f:
                            judgement_4 = json.load(f)
                            rating_4 = judgement_4.get('ratings', [])
                            evidence_4 = judgement_4.get('evidence', [])

                    if judgement_8_path.exists():
                        with open(judgement_8_path, 'r', encoding='utf-8') as f:
                            judgement_8 = json.load(f)
                            rating_8 = judgement_8.get('ratings', [])
                            evidence_8 = judgement_8.get('evidence', [])

                    # Only output if either audit or judgement is null, or if 4 and 8 disagree
                    if not audit_4 or not audit_8:
                        continue

                    # Check for disagreement or null
                    disagreement = False
                    if rating_4 is not None and rating_8 is not None:
                        if rating_4 != rating_8:
                            disagreement = True
                        elif len(rating_4) != len(rating_8) or len(evidence_4) != len(evidence_8):
                            disagreement = True
                    else:
                        disagreement = True

                    if disagreement:
                        row = [
                            config_dir,
                            '4',
                            'guided',  # hard-coded mode, adjust as needed
                            n,
                            'V3',  # hard-coded item, adjust as needed
                            i,
                            criterion,
                            str(rating_4).replace('None', ''),
                            str(evidence_4).replace('None', ''),
                            str(rating_8).replace('None', ''),
                            str(evidence_8).replace('None', '')
                        ]
                        output.append(row)

            except Exception as e:
                print(f"Error processing {movie_path}: {e}", file=sys.stderr)

    # Write output
    for row in output:
        writer.writerow(row)

if __name__ == '__main__':
    main()
