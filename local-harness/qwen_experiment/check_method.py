import json

def check_method(log_path, original_path):
    with open(log_path, 'r', encoding='utf-8') as f:
        log = json.load(f)
    with open(original_path, 'r', encoding='utf-8') as f:
        original_text = f.read().strip()

    # 提取真实 choices
    choices = log['raw']['choices'][0]
    choice = choices['message']['content']
    # 解析 JSON 字符串
    try:
        choice_data = json.loads(choice)
    except json.JSONDecodeError:
        return None, None, None, None

    # 提取 grade
    grade = choice_data.get('grade', None)

    # 提取原回执 finish_reason
    finish_reason = choices.get('finish_reason', None)

    # 提取 quote 字段，判断是否包含非空引用
    quote = choice_data.get('quote', '').strip()
    has_non_empty_quote = len(quote) > 0

    # 检查 quote 是否在原始答案中逐字包含（不考虑空格、换行等）
    def contains_exact_substring(text, substring):
        # 去除多余空白符，比较子串
        text_clean = ' '.join(text.split())
        substring_clean = ' '.join(substring.split())
        return substring_clean in text_clean

    quote_in_original = contains_exact_substring(original_text, quote)

    # 返回结果
    return grade, finish_reason, has_non_empty_quote, quote_in_original
