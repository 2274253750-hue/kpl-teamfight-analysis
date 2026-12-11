from kpl_lab.material import load_case
from kpl_lab.check_sound import check_sound
from pathlib import Path

def audit_sound(movie, n):
    w = Path(__file__).resolve().parents[2]
    ff = next((w/'_work/btools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe'))
    c = load_case(n, 'auto', '8b')
    return check_sound(ff, w/'比赛回放选材'/c['source'], movie, c['start'], c['end'], c['speed'])

def register(r):
    r.add_tool('audit_sound', '测同源音轨和定格静音', {'type': 'object'}, audit_sound)
