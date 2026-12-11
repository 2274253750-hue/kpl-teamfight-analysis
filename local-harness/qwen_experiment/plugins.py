from qwen_experiment.story import analyze
from kpl_lab.render_movie import render_movie
from kpl_lab.media_qa import inspect_movie
def register(registry):
    registry.add_tool('draft', 'Generate a draft plan', {'type': 'object'}, analyze)
    registry.add_tool('render', 'Render a movie from a plan', {'type': 'object'}, render_movie)
    registry.add_tool('inspect_movie', 'Inspect a movie for quality', {'type': 'object'}, inspect_movie)
