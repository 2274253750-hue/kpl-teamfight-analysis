from qwen_experiment.picture_list import pictures
from qwen_experiment.inspect_score_image import inspect_image
import json
import sys

cards = json.loads(open('../_work/grading/cards.json', 'r', encoding='utf-8-sig').read())
for image in pictures(sys.argv[1]): print('\t'.join(str(v) for v in inspect_image(image, cards)))
