import statistics

def summarize_cost(rows):
    if not rows:
        return (None, None, None, None)
    call_count = len(rows)
    total_input_tokens = sum(float(row['prompt_tokens']) for row in rows)
    total_output_tokens = sum(float(row['completion_tokens']) for row in rows)
    elapsed_seconds = [float(row['elapsed_seconds']) for row in rows]
    median_elapsed = statistics.median(elapsed_seconds) if elapsed_seconds else 0.0
    return (call_count, total_input_tokens, total_output_tokens, median_elapsed)
