import os
import hashlib
import sys

def compute_sha256(file_path):
    sha256 = hashlib.sha256()
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256.update(chunk)
    return sha256.hexdigest()

def compare_files(file_a, file_b):
    try:
        sha_a = compute_sha256(file_a)
        sha_b = compute_sha256(file_b)
        return sha_a == sha_b
    except (OSError, FileNotFoundError):
        return False

def main():
    if len(sys.argv) != 4:
        print("Usage: python compare.py <directory A> <directory B> <output.tsv>")
        sys.exit(1)

    dir_a = sys.argv[1]
    dir_b = sys.argv[2]
    output_path = sys.argv[3]

    # Ensure directories exist
    if not os.path.isdir(dir_a):
        print(f"Error: Directory {dir_a} does not exist.")
        sys.exit(1)
    if not os.path.isdir(dir_b):
        print(f"Error: Directory {dir_b} does not exist.")
        sys.exit(1)

    # List all combined.jpg files recursively in dir_a
    combined_files = []
    for root, dirs, files in os.walk(dir_a):
        for file in files:
            if file == "combined.jpg":
                relative_path = os.path.relpath(os.path.join(root, file), dir_a)
                combined_files.append(relative_path)

    # Create output file
    with open(output_path, 'w') as out_file:
        out_file.write("relative_path\tsha256_A\tsha256_B\tmatch\n")

        for rel_path in combined_files:
            # Construct full path in dir_a
            file_a = os.path.join(dir_a, rel_path)

            # Construct equivalent path in dir_b
            file_b = os.path.join(dir_b, rel_path)

            # Check if file_b exists
            if not os.path.isfile(file_b):
                # Skip if file_b doesn't exist
                continue

            # Compute SHA-256 for both files
            sha_a = compute_sha256(file_a)
            sha_b = compute_sha256(file_b)
            match = "yes" if sha_a == sha_b else "no"

            # Write to output
            out_file.write(f"{rel_path}\t{sha_a}\t{sha_b}\t{match}\n")

    print(f"Comparison completed. Results written to {output_path}")

if __name__ == "__main__":
    main()
