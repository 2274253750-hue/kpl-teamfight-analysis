import json
from qwen_experiment.read_catalog import read_catalog

def catalog_hits(catalog_path, ocr_path):
    catalog = read_catalog(catalog_path)
    with open(ocr_path, 'r', encoding='utf-8') as f:
        ocr_data = json.load(f)
    hits = []
    for row in ocr_data.get('rows', []):
        real_text = row[1]
        for original_name, official_explanation in catalog:
            if original_name in real_text:
                hits.append((original_name, official_explanation, real_text))
                break
    return hits
