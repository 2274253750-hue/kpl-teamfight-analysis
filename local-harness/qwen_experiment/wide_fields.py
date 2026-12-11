import json
from pathlib import Path
from kpl_lab.field_text import field_text
from kpl_lab.source_fields import source_fields as original_fields
def source_fields(rows):
    cfg = json.loads(Path('experiment_bootstrap/1189.response.txt').read_text(encoding='utf-8-sig'))
    result = original_fields(rows)
    for side in ['left', 'right']:
        result[side] = field_text(rows, *cfg[side + '_window'])
    return result
