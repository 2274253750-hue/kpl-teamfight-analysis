from qwen_experiment.valid_receipt import valid_receipt

def audit_sheet(sheet_folder, judge, count):
    image_path = sheet_folder / 'combined.jpg'
    json_dir = sheet_folder / 'judgement.json'
    json_path = json_dir / judge
    
    if not image_path.exists() or not json_path.exists():
        return False
    
    model_name = f'qwen3-vl:{judge}b-instruct-q4_K_M'
    result = valid_receipt(json_path, image_path, model_name, count)
    return result
