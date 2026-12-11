from kpl_lab.frame_tools import extract, Region

def handler(case, second, region='full'):
    return vars(extract(case, second, Region(region)))

def register(registry):
    registry.add_tool('extract_frame', '原片精准取帧', {
        "case": {"type": "string", "required": true},
        "second": {"type": "number", "required": true},
        "region": {"type": "string", "default": "full"}
    }, handler)
