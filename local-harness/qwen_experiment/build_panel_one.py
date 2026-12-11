import qwen_experiment.panel_input
import qwen_experiment.run_canvas_one

def build_one(size, mode, n, region, enabled, kind, directory, old_log, source_jpg):
    png_path = qwen_experiment.panel_input.panel_input(source_jpg, region, enabled, directory)
    qwen_experiment.run_canvas_one.run_one(size, mode, n, kind, old_log, png_path)
