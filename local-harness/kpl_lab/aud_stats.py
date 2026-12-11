import numpy as np

def aud_stats(x, y, z):
    n = min(len(x), len(y))
    if n < 8000 or np.var(x[:n]) == 0 or np.var(y[:n]) == 0:
        return None
    correlation = np.corrcoef(x[:n], y[:n])[0, 1]
    peak = float(np.max(np.abs(z)))
    rms = float(np.sqrt(np.mean(np.square(z.astype(float)))))
    return {'n': n, 'correlation': correlation, 'peak': peak, 'rms': rms}
