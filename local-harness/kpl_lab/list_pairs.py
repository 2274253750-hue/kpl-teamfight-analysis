from pathlib import Path

def list_pairs(a, b, lab):
    lab_path = Path(lab)
    for size in ('4', '8'):
        for mode in ('auto', 'guided'):
            for n in ('01', '02', '03', '07', '08', '09'):
                pathA = lab_path / 'runs' / a / size / mode / n / 'movie.mp4'
                pathB = lab_path / 'runs' / b / size / mode / n / 'movie.mp4'
                logA = pathA.with_name('log.json')
                logB = pathB.with_name('log.json')
                if (logA.exists() and logB.exists() and
                    pathA.exists() and pathB.exists() and
                    pathA.stat().st_size > 0 and pathB.stat().st_size > 0):
                    yield (size, mode, n, pathA, pathB)
