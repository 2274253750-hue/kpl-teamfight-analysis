import json
import sys

def main():
    if len(sys.argv) != 4:
        print("Usage: python script.py A.jsonl B.jsonl label", file=sys.stderr)
        sys.exit(1)
    
    a_file = sys.argv[1]
    b_file = sys.argv[2]
    label = sys.argv[3]
    
    # Read both files
    a_lines = []
    with open(a_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                a_lines.append(json.loads(line))
    
    b_lines = []
    with open(b_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                b_lines.append(json.loads(line))
    
    # Ensure same number of lines
    if len(a_lines) != len(b_lines):
        print("Error: A and B files must have the same number of lines.", file=sys.stderr)
        sys.exit(1)
    
    # Process each pair
    results = []
    
    for i, (a_data, b_data) in enumerate(zip(a_lines, b_lines)):
        # Extract size, mode, n
        a_size = a_data.get("size")
        a_mode = a_data.get("mode")
        a_n = a_data.get("n")
        b_size = b_data.get("size")
        b_mode = b_data.get("mode")
        b_n = b_data.get("n")
        
        if not (a_size and a_mode and a_n and b_size and b_mode and b_n):
            print(f"Skipping line {i + 1}: missing required fields", file=sys.stderr)
            continue
        
        # Extract score for label
        a_score = a_data.get("score")
        b_score = b_data.get("score")
        
        # Ensure score is list
        if not isinstance(a_score, list) or not isinstance(b_score, list):
            print(f"Skipping line {i + 1}: invalid score structure", file=sys.stderr)
            continue
        
        # Get the actual score for label
        a_val = a_score[0].get(label)
        b_val = b_score[0].get(label)
        
        # Validate both are numbers
        if a_val is not None and b_val is not None:
            try:
                a_val = float(a_val)
                b_val = float(b_val)
                delta = b_val - a_val
            except ValueError:
                delta = None
        else:
            delta = None
        
        results.append({
            "size": a_size,
            "mode": a_mode,
            "n": a_n,
            "a": a_val,
            "b": b_val,
            "delta": delta
        })
    
    # Output 24 lines (6 segments × 4 groups)
    for i in range(len(results)):
        if (i + 1) % 4 == 1:  # Group 1
            print(json.dumps(results[i]))
        elif (i + 1) % 4 == 2:  # Group 2
            print(json.dumps(results[i]))
        elif (i + 1) % 4 == 3:  # Group 3
            print(json.dumps(results[i]))
        else:  # Group 4
            print(json.dumps(results[i]))
    
    # Ensure 24 lines total
    if len(results) < 24:
        # Pad with empty lines if necessary
        while len(results) < 24:
            results.append({
                "size": "",
                "mode": "",
                "n": "",
                "a": None,
                "b": None,
                "delta": None
            })
        for i in range(len(results)):
            if (i + 1) % 4 == 1:  # Group 1
                print(json.dumps(results[i]))
            elif (i + 1) % 4 == 2:  # Group 2
                print(json.dumps(results[i]))
            elif (i + 1) % 4 == 3:  # Group 3
                print(json.dumps(results[i]))
            else:  # Group 4
                print(json.dumps(results[i]))

if __name__ == "__main__":
    main()
