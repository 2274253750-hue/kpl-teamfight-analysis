def pcm_cmd(ff, path, start, seconds, tempo):
    return [
        ff,
        "-ss", start,
        "-i", path,
        "-af", f"atrim=duration={seconds},atempo={tempo}",
        "-vn", "-ac", "1", "-ar", "8000", "-f", "f32le", "pipe:1"
    ]
