from qwen_experiment import score_frames, frame_record

from pathlib import Path
import json

def frames_for(n, item, qa_dir):
    records = json.loads((Path(qa_dir) / 'qa.json').read_text(encoding='utf-8'))
    paths = score_frames.paths_for(n, str(qa_dir), item)
    return [frame_record.frame_record(records, path) for path in paths]
