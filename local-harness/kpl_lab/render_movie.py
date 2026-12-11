import importlib.util
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

def render_movie(c, economic, analysis, out_path):
    WORK = DEST = None
    with TemporaryDirectory(dir=Path(__file__).parent) as td:
        WORK = DEST = Path(td)
        c = deepcopy(c); from kpl_lab.flat_text import clean; analysis = clean(analysis)
        c['economic'] = economic
        c['method'] = analysis['method']
        c['reason'] = analysis['reason']
        c['steps'] = analysis['steps']
        c['review'] = {'caption': analysis['caption']}
        spec = importlib.util.spec_from_file_location("_work.render_cases", Path(__file__).resolve().parents[2]/'_work/render_cases.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for i, obs in enumerate(c['observations']):
            t = obs['t']
            stage = None
            for s in reversed(analysis['stages']):
                if s['t'] <= t:
                    stage = s
                    break
            c['observations'][i]['note'] = stage['note'] if stage else '待确认'
            c['observations'][i]['result'] = stage['result'] if stage else '待确认'
        module.WORK = WORK; module.DEST = DEST; module.render(c)
        dest_mp4 = list(DEST.glob("*.mp4"))[0]
        dest_mp4.replace(out_path)
