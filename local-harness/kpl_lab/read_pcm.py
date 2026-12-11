from subprocess import check_output
import numpy as np
from kpl_lab.pcm_cmd import pcm_cmd
import subprocess

def read_pcm(ff, path, start, seconds, tempo=1):
    argv = pcm_cmd(str(ff), str(path), str(start), seconds, tempo)
    data = np.frombuffer(check_output(argv, stderr=subprocess.DEVNULL), dtype='<f4')
    return data
