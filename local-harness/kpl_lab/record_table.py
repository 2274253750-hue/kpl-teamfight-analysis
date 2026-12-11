import csv

def record_table(rows, path):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        csv.writer(f, delimiter='\t').writerows(rows)
    return len(rows) - 1
