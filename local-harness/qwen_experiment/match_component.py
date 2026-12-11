def match_component(component_content, model_response):
    # 统一换行和末尾换行
    component_content = component_content.replace('\r\n', '\n').replace('\r', '\n').strip('\n') + '\n'
    model_response = model_response.replace('\r\n', '\n').replace('\r', '\n').strip('\n') + '\n'

    # 检查是否在模型响应正文或完整代码围栏中存在完全匹配的组件
    # 假设模型响应可能包含多个代码块（以三重引号或代码围栏标记）
    # 这里简单处理：找第一个完整代码块并检查是否匹配
    import re

    # 找到第一个完整代码块（以 ``` 开头，以 ``` 或换行结尾）
    code_blocks = re.finditer(r'```[^`]*```', model_response)
    for match in code_blocks:
        code_block = match.group(0).strip()
        if code_block == component_content:
            return True
    # 也可以检查正文部分（非代码块）
    if model_response.count('\n') > 0:
        # 尝试分割出正文部分（代码块除外）
        lines = model_response.splitlines()
        # 尝试从第一个非代码块位置开始匹配
        i = 0
        while i < len(lines):
            if lines[i].strip().startswith('```'):
                i += 1
                continue
            # 检查是否是纯文本块
            text_block = '\n'.join(lines[i:])
            if text_block.strip() == component_content.strip():
                return True
            i += 1
    # 尝试匹配完整代码块内容
    code_blocks = re.finditer(r'```[^`]*```', model_response)
    for match in code_blocks:
        code_block = match.group(0).strip()
        if code_block == component_content:
            return True
    # 检查是否匹配非代码块正文
    if model_response.count('\n') > 0:
        # 尝试分割出正文部分
        lines = model_response.splitlines()
        for i in range(len(lines)):
            if lines[i].strip().startswith('```'):
                continue
            # 构建当前文本块
            text_block = '\n'.join(lines[i:]).strip()
            if text_block == component_content.strip():
                return True
    return False
