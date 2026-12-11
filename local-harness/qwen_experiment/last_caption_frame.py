from pathlib import Path

def last_frame(directory):
    p = Path(directory)
    if not p.exists():
        raise ValueError("Directory does not exist")
    frames = sorted(p.glob("frame_*.jpg"), key=lambda f: float(f.stem.split('_')[-1]))
    if not frames:
        raise ValueError("No frame files found")
    return frames[-1].resolve()
