from local_harness import Registry
from qwen_experiment.resume_sheets import sheets
from qwen_experiment.qa_single import qa_movie

def register(registry):
    registry.add_tool('sheets', 'Generate or return review sheets', {'type': 'object', 'properties': {'base': {'type': 'string'}, 'labels': {'type': 'array', 'items': {'type': 'string'}}}}, sheets)
    registry.add_tool('movie', 'Decode and process movie file', {'type': 'object', 'properties': {'movie': {'type': 'string'}}}, qa_movie)
