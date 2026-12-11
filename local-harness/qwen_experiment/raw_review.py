import json

def raw_review(logpath):
    with open(logpath, 'r', encoding='utf-8') as f:
        log = json.load(f)
    model = log['model']
    image_sha256 = log['inputs'][0]['image_sha256']
    prompt = log['inputs'][0]['prompt']
    raw_id = log['raw']['id']
    first_choice = log['raw']['choices'][0]
    finish_reason = first_choice['finish_reason']
    message_content = first_choice['message']['content']
    response_dict = json.loads(message_content)
    return (model, image_sha256, prompt, raw_id, finish_reason, response_dict)
