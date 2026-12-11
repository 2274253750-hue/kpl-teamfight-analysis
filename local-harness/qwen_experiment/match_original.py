def match_original(prompt, raw_text):
    start_marker = "【原始视频转录】\n"
    start_pos = prompt.find(start_marker)
    if start_pos == -1:
        return False

    end_marker = "\n【共享观测】\n"
    end_pos = prompt.find(end_marker, start_pos)
    if end_pos == -1:
        end_pos = len(prompt)

    extracted = prompt[start_pos + len(start_marker):end_pos]
    return extracted == raw_text
