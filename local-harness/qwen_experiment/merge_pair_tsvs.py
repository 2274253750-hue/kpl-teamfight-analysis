import os
import sys
import glob

def merge_pair_tsvs(root_dir, output_path):
    """
    递归查找根目录下所有名为 pair.tsv 的文件，合并并添加文件路径列。
    输出为 UTF-8 编码的 TSV 文件，包含五列：文件路径、检查序号、4B分、8B分、状态。
    """
    # 构造 glob 模式匹配所有 pair.tsv 文件
    pattern = os.path.join(root_dir, '**', 'pair.tsv')
    
    # 收集所有匹配的文件路径
    file_paths = glob.glob(pattern, recursive=True)
    
    # 检查是否有文件
    if not file_paths:
        print("未找到任何 pair.tsv 文件。")
        return
    
    # 打开输出文件
    with open(output_path, 'w', encoding='utf-8') as outfile:
        # 写入表头
        outfile.write("文件路径\t检查序号\t4B分\t8B分\t状态\n")
        
        # 遍历每个 pair.tsv 文件
        for file_path in file_paths:
            try:
                with open(file_path, 'r', encoding='utf-8-sig') as infile:
                    # 跳过第一行（表头）—— 但根据题目说明，这些文件无表头
                    # 因此我们从第二行开始读取（实际上是第一行，因为无表头）
                    for line_num, line in enumerate(infile, 1):
                        if line.strip() == "":
                            continue
                        # 分割行内容（按制表符）
                        fields = line.strip().split('\t')
                        if len(fields) != 4:
                            print(f"警告：文件 {file_path} 第 {line_num} 行字段数不匹配（应为4列），跳过。")
                            continue
                        
                        # 添加文件路径列，并写入输出
                        outfile.write(f"{file_path}\t{fields[0]}\t{fields[1]}\t{fields[2]}\t{fields[3]}\n")
            except Exception as e:
                print(f"处理文件 {file_path} 时出错：{e}")
                continue

if __name__ == "__main__":
    # 检查命令行参数
    if len(sys.argv) != 3:
        print("用法：python merge_pair_tsvs.py <根目录> <输出路径>")
        sys.exit(1)
    
    root_directory = sys.argv[1]
    output_file = sys.argv[2]
    
    # 检查根目录是否存在
    if not os.path.isdir(root_directory):
        print(f"错误：根目录 '{root_directory}' 不存在或不是目录。")
        sys.exit(1)
    
    # 执行合并
    merge_pair_tsvs(root_directory, output_file)
    print(f"合并完成。结果已保存至：{output_file}")
