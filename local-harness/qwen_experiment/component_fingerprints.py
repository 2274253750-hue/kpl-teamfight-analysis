import os
import hashlib

def fingerprint_files(paths):
    for path in paths:
        if not os.path.exists(path):
            print(f"⚠️  File not found: {path}")
            continue
        if not os.path.isfile(path):
            print(f"⚠️  Not a file: {path}")
            continue
        size = os.path.getsize(path)
        sha256 = hashlib.sha256()
        with open(path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256.update(chunk)
        print(f"{path}\n  Size: {size} bytes\n  SHA256: {sha256.hexdigest()}\n")

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python fingerprint.py <file1> <file2> ...")
        sys.exit(1)
    fingerprint_files(sys.argv[1:])
