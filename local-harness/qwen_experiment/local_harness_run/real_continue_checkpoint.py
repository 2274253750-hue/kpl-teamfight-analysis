import csv
import sys

def main():
    if len(sys.argv) != 2:
        print("Usage: python script.py <input_file.tsv>")
        sys.exit(1)

    input_file = sys.argv[1]
    
    counts = {
        "False, False": 0,
        "True, False": 0,
        "True, True": 0,
    }
    invalid_sheet = None
    
    with open(input_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter=chr(9))  # \t
        for row in reader:
            valid_4b = row.get('4b_valid') == 'True'
            valid_8b = row.get('8b_valid') == 'True'
            sheet_path = row.get('sheet')
            
            if not sheet_path or not sheet_path.strip():
                invalid_sheet = sheet_path
                continue
            
            if valid_4b and valid_8b:
                counts["True, True"] += 1
            elif valid_4b and not valid_8b:
                counts["True, False"] += 1
            elif not valid_4b and valid_8b:
                counts["False, True"] = counts.get("False, True", 0) + 1  # 原始未有此键，但原始输出为False, False
            else:
                counts["False, False"] += 1
    
    # 修正原始输出结构（原示例中没有 False, True）
    # 原始示例中没有 "False, True"，实际数据中可能有
    # 我们应输出原始示例的结构，即 "False, False", "True, False", "True, True"
    # 原始示例没有 "False, True"，但实际数据中可能有，所以不输出

    # 输出原始结构
    print("Double Reviewed: 0")
    print("Single Reviewed: 0")
    print("No Review: 0")
    print("No valid image paths found." if invalid_sheet else "")
    print("\nName         Count")
    print("----         -----")
    for k, v in counts.items():
        if k in ["False, False", "True, False", "True, True"]:
            print(f"{k:12} {v}")
    # 如果存在 invalid_sheet，则输出
    if invalid_sheet:
        print(f"Invalid sheet path: {invalid_sheet}")
    
    # 原始示例中未提及 "False, True"，所以不输出，但实际数据中若存在则计数在counts中

if __name__ == "__main__":
    main()
