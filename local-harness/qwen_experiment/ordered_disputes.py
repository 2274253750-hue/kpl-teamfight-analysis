import csv
import sys

def main():
    disputes_tsv = sys.argv[1]
    claimed_tsv = sys.argv[2]

    # 读取 disputes TSV 文件，使用 csv.DictReader 处理引号和字段
    with open(disputes_tsv, 'r', encoding='utf-8') as f:
        disputes_reader = csv.DictReader(f, delimiter='\t')
        disputes_lines = [row for row in disputes_reader]

    # 读取 claimed TSV 文件，解析为元组列表
    with open(claimed_tsv, 'r', encoding='utf-8') as f:
        claimed_reader = csv.DictReader(f, delimiter='\t')
        claimed_set = set()
        for row in claimed_reader:
            claimed_set.add((
                row['config'],
                row['size'],
                row['mode'],
                row['n'],
                row['item'],
                row['opportunity']
            ))

    # 调用 next_disputes
    from qwen_experiment.next_disputes import next_disputes
    sorted_lines = next_disputes(disputes_lines, claimed_set)

    # 写回 disputes TSV 文件，保留原字段和引号，写表头
    output_tsv = disputes_tsv.replace('.tsv', '_sorted.tsv')  # 可选：输出带后缀的文件
    with open(output_tsv, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=disputes_reader.fieldnames, delimiter='\t')
        writer.writeheader()
        writer.writerows(sorted_lines)

    print(f"Sorted disputes saved to: {output_tsv}")

if __name__ == '__main__':
    main()
