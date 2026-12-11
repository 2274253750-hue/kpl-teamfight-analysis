import os
import json
from qwen_experiment.picture_list import pictures
from qwen_experiment.identify_sheet import identify_sheet
from qwen_experiment.dual_review import double_blind_rating

def main(tsv_path):
    for img_path in pictures(tsv_path):
        judges_dir = os.path.dirname(img_path)  # 同级judges目录
        judgements_file = os.path.join(judges_dir, 'judgement.json')
        if os.path.exists(judgements_file):
            continue  # 已完成跳过

        try:
            n, label = identify_sheet(img_path)
            double_blind_rating(n, label, img_path, judgements_file)
        except Exception as e:
            print(f"Error processing {img_path}: {e}")
            continue  # 保留错误并继续

if __name__ == '__main__':
    import sys
    tsv_path = sys.argv[1] if len(sys.argv) > 1 else 'qwen_experiment/review_images_list.tsv'
    main(tsv_path)
