from qwen_experiment.baseline_v1 import run_draft, run_render

def register(registry):
    registry.add_tool("run_draft", "Run draft generation tool.", {}, run_draft)
    registry.add_tool("run_render", "Run rendering tool.", {}, run_render)
