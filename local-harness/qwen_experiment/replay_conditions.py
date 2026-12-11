import json
import os

def main():
    # 定义每个文件要读取的索引
    files = [
        ("1419.response.txt", [0, 1]),  # 全部2项
        ("1423.response.txt", [0]),     # 仅下标0
        ("1430.response.txt", [0]),     # 单个对象
        ("1487.response.txt", [0, 1, 2]) # 全部3项
    ]
    
    # 所有要输出的条目
    output_entries = []
    
    for file_name, indices in files:
        file_path = os.path.join("experiment_bootstrap", file_name)
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 可能多行，所以用 json.loads 处理整个内容
        # 注意：原始内容是多行JSON数组，我们直接解析整个文件
        try:
            # 尝试解析整个文件内容为列表
            # 如果是单个对象，它应该是一个 JSON 数组，但只有一个对象
            data = json.loads(content)
            
            # 检查是否是数组
            if not isinstance(data, list):
                # 如果不是数组，尝试提取第一个对象
                data = [data]
            elif not data:
                continue  # 跳过空数组
            
            # 取指定索引
            selected = []
            for idx in indices:
                if idx < len(data):
                    selected.append(data[idx])
                else:
                    print(f"Warning: index {idx} out of range for file {file_name}")
            
            # 输出所有选中的条目
            for item in selected:
                # 确保是对象（非数组）才能打印完整JSONL
                if isinstance(item, dict):
                    output_entries.append(item)
                else:
                    print(f"Warning: not a dict in {file_name} at index {indices}")
        
        except json.JSONDecodeError:
            print(f"Error decoding {file_name}: not valid JSON")
        except Exception as e:
            print(f"Error with {file_name}: {e}")
    
    # 输出所有选中的条目，每个条目一行，作为JSONL
    for item in output_entries:
        print(json.dumps(item, ensure_ascii=False, indent=None))
    


if __name__ == "__main__":
    main()
