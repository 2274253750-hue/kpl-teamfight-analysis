import os
import sys

def main():
    if len(sys.argv) != 2:
        print("Usage: python script.py <candidate_directory>", file=sys.stderr)
        sys.exit(1)

    candidate_dir = sys.argv[1]
    if not os.path.isdir(candidate_dir):
        print("Error: Not a valid directory.", file=sys.stderr)
        sys.exit(1)

    header = "path\tbytes"
    print(header)

    # Walk through the directory tree
    for root, dirs, files in os.walk(candidate_dir):
        # We're looking for the literal directory 'sheet' that contains 'combined.jpg'
        if 'sheet' in dirs:
            sheet_dir = os.path.join(root, 'sheet')
            if os.path.isdir(sheet_dir):
                for filename in os.listdir(sheet_dir):
                    if filename == 'combined.jpg':
                        full_path = os.path.join(sheet_dir, filename)
                        try:
                            byte_count = os.path.getsize(full_path)
                            print(f"{full_path}\t{byte_count}")
                        except OSError:
                            continue

if __name__ == "__main__":
    main()
