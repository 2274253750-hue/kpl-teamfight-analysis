import os
import json
from kpl_lab.list_pairs import list_pairs
from qwen_experiment.prepare_canvas import prepare
from qwen_experiment.run_canvas_one import run_one

def run_development_batch():
    pairs = list_pairs('baseline', 'summary', 'qwen_experiment')
    for (size, mode, n, mp4A, mp4B) in pairs:
        watch_dir = f"qwen_experiment/runs/watch_config/{size}/{mode}/{n}"
        input_dir = f"qwen_experiment/same_canvas_inputs/{size}/{mode}/{n}"
        try:
            pngs = prepare(watch_dir, input_dir)
            watch_png, text_png = pngs
            # Run watch canvas
            old_log = os.path.join(watch_dir, "log.json")
            try:
                run_one(size, mode, n, "canvas_watch_v2", old_log, watch_png)
            except:
                import traceback
                traceback.print_exc()
            try:
                run_one(size, mode, n, "canvas_text_v2", old_log, text_png)
            except:
                import traceback
                traceback.print_exc()
        except Exception as e:
            print(f"Error processing ({size}, {mode}, {n}): {str(e)}")
            continue  # Continue to next pair even if this one fails

if __name__ == "__main__":
    run_development_batch()
