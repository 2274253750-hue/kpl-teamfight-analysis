from qwen_experiment.panel_input import panel_input
import qwen_experiment
from local_harness import Registry

def register(registry):
    registry.add_tool(
        'panel_switch',
        'Switch panel mode and enable/disable panel',
        {
            'type': 'object',
            'properties': {
                'image': {'type': 'string', 'description': 'Image path or URL'},
                'mode': {'type': 'string', 'description': 'Mode to switch to'},
                'enabled': {'type': 'boolean', 'description': 'Whether to enable the panel'},
                'directory': {'type': 'string', 'description': 'Directory path for panel context'}
            },
            'required': ['image', 'mode']
        },
        qwen_experiment.panel_input.panel_input
    )
