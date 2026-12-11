import csv

def read_pairs(path):
    result = {}
    try:
        with open(path, 'r', encoding='utf-8-sig') as f:
            reader = csv.reader(f, delimiter='\t')
            for row in reader:
                if len(row) != 4:
                    continue
                try:
                    id_val = int(row[0])
                except ValueError:
                    continue
                if id_val in result:
                    continue
                result[id_val] = row
    except FileNotFoundError:
        pass
    return result
