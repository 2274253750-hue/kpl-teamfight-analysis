def totals(rows):
    total_attempts = len(rows)
    movies = sum(1 for row in rows if row['movie_mp4_exists_and_nonempty'] == 'yes')
    sum_prompt = sum(int(row['prompt_tokens']) for row in rows)
    sum_completion = sum(int(row['completion_tokens']) for row in rows)
    sum_elapsed = sum(float(row['elapsed_seconds']) for row in rows)
    return {
        'attempts': total_attempts,
        'movies': movies,
        'sum_prompt': sum_prompt,
        'sum_completion': sum_completion,
        'sum_elapsed': sum_elapsed
    }
