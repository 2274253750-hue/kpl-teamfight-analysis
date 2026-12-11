from pathlib import Path
if __name__ == '__main__':
    from local_harness import Registry, load_plugin
    r = Registry()
    load_plugin('kpl_lab/audio_plugin.py', r)
    for movie in Path('qwen_experiment/runs').glob('*/*/*/*/movie.mp4'):
        score_qa_path = movie.parent / 'score_qa' / 'qa.json'
        if score_qa_path.exists() and not (movie.parent / 'sound_qa.json').exists():
            try:
                result = r.invoke('audit_sound', {'movie': str(movie), 'n': movie.parent.name})
                import json
                data = json.loads(result)
                if isinstance(data, dict) and len(data) > 0:
                    (movie.parent / 'sound_qa.json').write_text(json.dumps(data, ensure_ascii=False, indent=2))
            except Exception as e:
                print(f"Error processing {movie}: {e}")
