import os

def main():
    import sys
    if len(sys.argv) != 3:
        print("Usage: python script.py <directory> <tsv_filename>")
        sys.exit(1)
    
    dir_path = sys.argv[1]
    tsv_filename = sys.argv[2]
    
    # Validate directory
    if not os.path.isdir(dir_path):
        print(f"Error: '{dir_path}' is not a valid directory")
        sys.exit(1)
    
    # Write header
    with open(tsv_filename, 'w', encoding='utf-8') as f:
        f.write("path\tbytes\n")
    
    # Walk recursively, but only search within the given directory
    for root, dirs, files in os.walk(dir_path):
        for file in files:
            if file == "combined.jpg":
                file_path = os.path.join(root, file)
                file_size = os.path.getsize(file_path)
                with open(tsv_filename, 'a', encoding='utf-8') as f:
                    f.write(f"{file_path}\t{file_size}\n")

if __name__ == "__main__":
    main()
