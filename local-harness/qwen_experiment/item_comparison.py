import json
import csv
import sys

def reconcile_marks(ratings1, ratings2):
    consensus = []
    pending = []
    for i in range(len(ratings1)):
        val1 = ratings1[i]
        val2 = ratings2[i]
        if val1 is not None and val2 is not None and val1 == val2:
            consensus.append(i)
        else:
            pending.append(i)
    return consensus, pending

def read_json_file(filepath):
    """Read a JSON file and return the parsed data."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def record_table(rows, path):
    """Write rows to a TSV file."""
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        csv.writer(f, delimiter='\t').writerows(rows)
    return len(rows) - 1

def main():
    """Main function to process two JSON files and generate a TSV report."""
    if len(sys.argv) != 4:
        print("Usage: python script.py <judge1.json> <judge2.json> <output.tsv>")
        sys.exit(1)
    
    judge1_file = sys.argv[1]
    judge2_file = sys.argv[2]
    output_file = sys.argv[3]
    
    # Read the two JSON files
    try:
        judge1_data = read_json_file(judge1_file)
        judge2_data = read_json_file(judge2_file)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON format in {e}")
        sys.exit(1)
    
    # Ensure the data has the expected structure
    if 'ratings' not in judge1_data or 'ratings' not in judge2_data:
        print("Error: Both JSON files must contain a 'ratings' key.")
        sys.exit(1)
    
    ratings1 = judge1_data['ratings']
    ratings2 = judge2_data['ratings']
    
    # Reconcile the ratings
    try:
        consensus, pending = reconcile_marks(ratings1, ratings2)
    except ValueError as e:
        print(f"Error during reconciliation: {e}")
        sys.exit(1)
    
    # Prepare output rows
    rows = []
    for i in range(len(ratings1)):
        row = [
            i + 1,  # Item number (1-based)
            ratings1[i] if ratings1[i] is not None else "None",  # 4B value
            ratings2[i] if ratings2[i] is not None else "None",  # 8B value
            "Consensus" if i in consensus else "Pending"  # Status
        ]
        rows.append(row)
    
    # Write to TSV
    record_table(rows, output_file)
    print(f"Output written to {output_file}")
    print(f"Total items processed: {len(rows)}")

if __name__ == "__main__":
    main()
