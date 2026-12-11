def register(registry):
    registry.add_tool('draft', 'Generate a draft plan', {'type': 'object'}, analyze)
    registry.add_tool('render', 'Render a movie from a plan', {'type': 'object'}, render_movie)
    registry.add_tool('inspect_movie', 'Inspect a movie for quality', {'type': 'object'}, inspect_movie)
