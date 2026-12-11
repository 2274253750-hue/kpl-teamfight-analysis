import json

def compare_logs(pa, pb):
    with open(pa, 'r', encoding='utf-8') as f:
        log_a = json.load(f)
    with open(pb, 'r', encoding='utf-8') as f:
        log_b = json.load(f)
    
    # Check model match
    if log_a['model'] != log_b['model']:
        raise ValueError("Models differ")
    
    # Check request_id
    if log_a['request_id'] != log_b['request_id']:
        raise ValueError("Request IDs differ")
    
    # Check inputs: prompt text and image_sha256
    inputs_a = log_a.get('inputs', [])
    inputs_b = log_b.get('inputs', [])
    if len(inputs_a) != len(inputs_b):
        raise ValueError("Number of inputs differ")
    
    for i, (input_a, input_b) in enumerate(zip(inputs_a, inputs_b)):
        # Check prompt text
        if input_a.get('prompt') != input_b.get('prompt'):
            raise ValueError(f"Prompt text differs at index {i}")
        # Check image_sha256 (skip path, but check sha256 if present)
        sha_a = input_a.get('image_sha256')
        sha_b = input_b.get('image_sha256')
        if sha_a is None and sha_b is not None:
            raise ValueError(f"Image_sha256 missing in A at index {i}")
        if sha_b is None and sha_a is not None:
            raise ValueError(f"Image_sha256 missing in B at index {i}")
        if sha_a is not None and sha_b is not None and sha_a != sha_b:
            raise ValueError(f"Image_sha256 differs at index {i}")
    
    # Check raw.usage.prompt_tokens
    if log_a.get('raw', {}).get('usage', {}).get('prompt_tokens') != \
       log_b.get('raw', {}).get('usage', {}).get('prompt_tokens'):
        raise ValueError("Prompt tokens differ")
    
    # No need to compare images, MP4, seeds, temperature as per spec
    return True
