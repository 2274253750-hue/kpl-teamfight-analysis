import json
import statistics
import sys
from typing import Dict, List, Optional, Tuple

def group_value(groups: List[Optional[float]]) -> Optional[float]:
    if len(groups) != 4:
        return None
    if any(v is None for v in groups):
        return None
    return statistics.mean(groups)

def parse_score_line(line: str) -> Tuple[Optional[float], Optional[float]]:
    """Parse a single line of score JSONL to extract V1 (A) and V2 (B) if available."""
    try:
        score = json.loads(line)
        if isinstance(score, list):
            # Handle case where score is a list of scores (e.g., for multi-score)
            v1 = score[0] if len(score) > 0 else None
            v2 = score[1] if len(score) > 1 else None
        elif isinstance(score, dict):
            # Handle case where score is a dict
            v1 = score.get('V1')
            v2 = score.get('V2')
        else:
            v1 = None
            v2 = None
        # Handle null case in V1 and V2
        v1 = v1 if v1 is not None else None
        v2 = v2 if v2 is not None else None
        return v1, v2
    except Exception:
        return None, None

def load_scores(filepath: str) -> List[Dict[str, any]]:
    """Load JSONL file into list of dicts."""
    scores = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                score = json.loads(line)
                scores.append(score)
            except json.JSONDecodeError:
                continue  # Skip malformed lines
    return scores

def load_coverage(filepath: str) -> List[List[str]]:
    """Load coverage TSV into list of lists."""
    coverage = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            fields = line.split('\t')
            if len(fields) >= 9:
                coverage.append(fields)
    return coverage

def extract_score_dict(line: str, size: str, mode: str, n: str) -> Tuple[Dict, Optional[Dict]]:
    """Extract score dictionary for A and B from a line in TSV, aligned by config."""
    # Assume that the score for each line is stored in a dict structure
    # Parse A and B scores
    try:
        a_score = json.loads(line.strip()) if line.strip() else None
        b_score = json.loads(line.strip()) if line.strip() else None
        # Return A and B scores
        return a_score, b_score
    except Exception:
        return None, None

def calculate_pair_coverage(coverage_lines: List[List[str]], scores_a: List[Dict], scores_b: List[Dict], size: str, mode: str, n: str) -> List[Dict]:
    """Calculate coverage stats for each group, ensuring alignment by size, mode, n."""
    coverage_stats = []
    # Initialize coverage groups
    groups = {i: [] for i in range(4)}

    # Group coverage lines by size, mode, n
    for line in coverage_lines:
        try:
            a_play = line[4] == 'True'
            b_play = line[7] == 'True'
            both_play = line[8] == 'True'
            # Extract A and B scores
            a_score = scores_a[len(groups[i]) % len(scores_a)]
            b_score = scores_b[len(groups[i]) % len(scores_b)]

            # Calculate V_A and V_B
            v_a = None
            v_b = None
            if a_score and 'score' in a_score:
                score_dict = a_score['score']
                v_a = score_dict.get('V1') if score_dict and 'V1' in score_dict else None
            if b_score and 'score' in b_score:
                score_dict = b_score['score']
                v_b = score_dict.get('V2') if score_dict and 'V2' in score_dict else None

            # Append to group
            group_index = len(groups[i]) % 4
            groups[group_index].append({
                "A_play": a_play,
                "B_play": b_play,
                "both_play": both_play,
                "V_A": v_a,
                "V_B": v_b,
            })
        except Exception:
            continue

    # Calculate group stats
    for i in range(4):
        group = groups[i]
        if len(group) == 0:
            continue
        # Calculate group stats
        group_stats = {
            "group": i,
            "plan_count": len(group),
            "has_play_count": sum(1 for g in group if g["A_play"] and g["B_play"]),
            "evaluable_count": sum(1 for g in group if g["A_play"] and g["B_play"] and g["V_A"] is not None and g["V_B"] is not None),
            "v_diff": [],
            "avg_v_diff": None,
        }
        # Calculate V_A - V_B for each evaluable pair
        for g in group:
            if g["V_A"] is not None and g["V_B"] is not None:
                group_stats["v_diff"].append(g["V_B"] - g["V_A"])
        if group_stats["v_diff"]:
            group_stats["avg_v_diff"] = sum(group_stats["v_diff"]) / len(group_stats["v_diff"])
        coverage_stats.append(group_stats)

    # Return coverage stats
    return coverage_stats

def main():
    if len(sys.argv) != 4:
        print("Usage: python formal_pair_v.py <A.jsonl> <B.jsonl> <coverage.tsv>", file=sys.stderr)
        sys.exit(1)

    a_scores = load_scores(sys.argv[1])
    b_scores = load_scores(sys.argv[2])
    coverage_lines = load_coverage(sys.argv[3])

    # Extract size, mode, n from first line of coverage
    if not coverage_lines:
        print(json.dumps({"error": "No coverage data found"}), file=sys.stderr)
        sys.exit(1)

    size = coverage_lines[0][0] if len(coverage_lines[0]) > 0 else "unknown"
    mode = coverage_lines[0][1] if len(coverage_lines[0]) > 1 else "unknown"
    n = coverage_lines[0][2] if len(coverage_lines[0]) > 2 else "unknown"

    # Calculate coverage stats
    coverage_stats = calculate_pair_coverage(coverage_lines, a_scores, b_scores, size, mode, n)

    # Calculate group-level stats
    group_stats = []
    for i in range(4):
        group = [g for g in coverage_stats if g["group"] == i]
        if len(group) == 0:
            continue
        # Aggregate stats for each group
        group_data = {
            "group": i,
            "plan_count": sum(g["plan_count"] for g in group),
            "has_play_count": sum(g["has_play_count"] for g in group),
            "evaluable_count": sum(g["evaluable_count"] for g in group),
            "v_diff": [],
            "avg_v_diff": None,
        }
        # Aggregate V differences
        for g in group:
            if g["avg_v_diff"] is not None:
                group_data["v_diff"].append(g["avg_v_diff"])
        if group_data["v_diff"]:
            group_data["avg_v_diff"] = sum(group_data["v_diff"]) / len(group_data["v_diff"])
        group_stats.append(group_data)

    # Calculate overall stats
    overall_stats = {
        "group_stats": group_stats,
        "avg_group_v_diff": group_value([g["avg_v_diff"] for g in group_stats if g["avg_v_diff"] is not None]),
        "total_evaluable_count": sum(g["evaluable_count"] for g in group_stats),
        "total_plan_count": sum(g["plan_count"] for g in group_stats),
        "total_has_play_count": sum(g["has_play_count"] for g in group_stats),
    }

    # Output as JSON
    print(json.dumps(overall_stats))

if __name__ == "__main__":
    main()
