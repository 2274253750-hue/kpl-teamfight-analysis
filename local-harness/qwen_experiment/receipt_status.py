import sys
import csv
import os

def main():
    if len(sys.argv) != 2:
        print("Usage: python receipt_status.py <input.tsv>")
        return

    input_file = sys.argv[1]
    valid_count = 0
    invalid_count = 0
    missing_review_count = 0
    missing_review_first_line = None

    with open(input_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter='\t')
        for row in reader:
            config = row.get('config')
            size = row.get('size')
            mode = row.get('mode')
            n = row.get('n')
            label = row.get('label')
            # 4b_valid 和 8b_valid 是布尔字段
            four_b_valid = row.get('4b_valid', '').lower() == 'true'
            eight_b_valid = row.get('8b_valid', '').lower() == 'true'

            # sheet 指向的路径，检查是否为有效路径
            sheet_path = row.get('sheet')
            sheet_exists = False
            if sheet_path:
                sheet_exists = os.path.exists(sheet_path)

            # 检查是否缺任一评
            is_missing_review = not four_b_valid or not eight_b_valid

            if is_missing_review:
                missing_review_count += 1
                if missing_review_first_line is None:
                    missing_review_first_line = row

            else:
                # 检查是否有效（即两个都为 True）
                if four_b_valid and eight_b_valid:
                    valid_count += 1
                else:
                    invalid_count += 1

    print(f"Valid: {valid_count}")
    print(f"Invalid: {invalid_count}")
    print(f"Missing Review: {missing_review_count}")
    
    if missing_review_first_line:
        print("First line missing review:")
        print(f"  config: {missing_review_first_line.get('config')}")
        print(f"  size: {missing_review_first_line.get('size')}")
        print(f"  mode: {missing_review_first_line.get('mode')}")
        print(f"  n: {missing_review_first_line.get('n')}")
        print(f"  label: {missing_review_first_line.get('label')}")
        print(f"  4b_valid: {missing_review_first_line.get('4b_valid')}")
        print(f"  8b_valid: {missing_review_first_line.get('8b_valid')}")
        print(f"  sheet: {missing_review_first_line.get('sheet')}")
    else:
        print("No missing review found.")

if __name__ == "__main__":
    main()
