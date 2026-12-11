from kpl_lab.list_pairs import list_pairs
from kpl_lab.pair_row import pair_row
import csv
from pathlib import Path

def write_pairs(pairs, out_file):
    lab = Path(__file__).resolve().parent
    with open(out_file, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, delimiter='\t')
        headers = ['配置A', '配置B', '大小', '模式', '片段', 'A请求号', 'B请求号', 'A图像哈希', 'B图像哈希', 'A成片哈希', 'B成片哈希', '成片字节完全相同']
        writer.writerow(headers)
        count = 0
        for a, b in pairs:
            row = pair_row(a, b, *list_pairs(a, b, lab))
            if row:
                writer.writerow(row)
                count += 1
    return count
