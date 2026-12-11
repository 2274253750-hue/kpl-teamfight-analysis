import csv
import os

def pair_row(a, b, *p):
    """生成器函数，用于逐行处理配对行"""
    # 假设 p 是一个可迭代对象，包含需要的字段
    # 例如 p 可能包含 A请求号、B请求号等字段
    yield a, b, *p

def list_pairs(a, b, lab):
    """生成器函数，用于生成所有配对行"""
    # 示例：假设 lab 是一个生成器或可迭代对象
    # 实际逻辑应根据 lab 的内容调整
    # 这里假设 lab 提供的是需要配对的字段
    for item in lab:
        # 根据实际数据结构调整
        yield item

def write_pairs(pairs, out_file):
    """写入配对数据到 CSV 文件"""
    with open(out_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, delimiter='\t')
        
        # 写入列头
        header = ["配置A", "配置B", "大小", "模式", "片段", "A请求号", "B请求号", "A图像哈希", "B图像哈希", "A成片哈希", "B成片哈希", "成片字节完全相同"]
        writer.writerow(header)
        
        # 写入配对数据行
        count = 0
        for row in pairs:
            # 确保每一行数据完整
            if len(row) == len(header):
                writer.writerow(row)
                count += 1
            else:
                # 可选：记录不完整行（根据需要可忽略或报错）
                pass
        
        return count

# 示例主函数，根据需要调整
def main():
    # 仅用于演示，实际使用时需要根据输入数据调整
    a = "配置A示例"
    b = "配置B示例"
    lab = [(1, 2, "大", "模式1", "片段1", "A1", "B1", "hashA", "hashB", "hashA1", "hashB1", True)]
    
    pairs = list(pair_row(a, b, *p) for p in lab)
    out_file = "output_pairs.txt"  # 示例输出文件名
    
    count = write_pairs(pairs, out_file)
    print(f"成功写入 {count} 行配对数据")

if __name__ == "__main__":
    main()
