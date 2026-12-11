import json
import os

def prepare(watch_dir, out_dir):
    # Read the combined.json file
    combined_json_path = os.path.join(watch_dir, "input_sheet", "combined.json")
    with open(combined_json_path, 'r') as f:
        data = json.load(f)
    
    # Get the top height from the first dictionary's bbox
    top_height = data[0]["bbox"][3]  # fourth element (0-indexed is 3)
    
    # Get the sibling combined.jpg path
    combined_jpg_path = os.path.join(watch_dir, "input_sheet", "combined.jpg")
    
    # Call make_pair
    from qwen_experiment.same_canvas_pair import make_pair
    watch_png, text_png = make_pair(combined_jpg_path, top_height, out_dir)
    
    return watch_png, text_png
