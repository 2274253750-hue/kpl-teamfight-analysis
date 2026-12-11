from kpl_lab.read_pcm import read_pcm
from kpl_lab.aud_stats import aud_stats

def check_sound(ff, src, movie, start, end, speed):
    n = end - start
    e = read_pcm(ff, src, start, n, 1 / speed)
    a = read_pcm(ff, movie, 0, n * speed, 1)
    z = read_pcm(ff, movie, n * speed + 1, 4, 1)
    return aud_stats(e, a, z)
