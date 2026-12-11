import sys
from pathlib import Path
import hashlib

from kpl_lab.list_pairs import list_pairs

def sha256_file(path: Path) -> str:
    hash_sha256 = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_sha256.update(chunk)
    return hash_sha256.hexdigest()

def main():
    if len(sys.argv) < 3:
        print("Usage: python script.py <configA> <configB>", file=sys.stderr)
        sys.exit(1)

    config_a = sys.argv[1]
    config_b = sys.argv[2]

    print("size\tmode\tn\tshaA\tshaB")

    for size, mode, n, path_a, path_b in list_pairs(config_a, config_b, 'qwen_experiment'):
        sha_a = sha256_file(path_a)
        sha_b = sha256_file(path_b)
        print(f"{size}\t{mode}\t{n}\t{sha_a}\t{sha_b}")

if __name__ == "__main__":
    main()
