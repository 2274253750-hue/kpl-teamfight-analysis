import pathlib

def source_path(relative):
    return pathlib.Path.cwd().parent / relative
