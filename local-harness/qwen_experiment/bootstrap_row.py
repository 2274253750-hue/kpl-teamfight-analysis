import pathlib

def bootstrap_row(folder, ident):
    folder = pathlib.Path(folder)
    prompt_path = str(folder / f"{ident}.prompt.txt")
    response_path = str(folder / f"{ident}.response.txt")
    stderr_path = str(folder / f"{ident}.stderr.txt")
    command_paths = ""
    response_size = ""

    if folder.exists() and (prompt_path := folder / f"{ident}.prompt.txt").exists():
        prompt_path = str(prompt_path)
    else:
        prompt_path = ""
    if (response_path := folder / f"{ident}.response.txt").exists():
        response_path = str(response_path)
        response_size = (folder / f"{ident}.response.txt").stat().st_size
    else:
        response_path = ""
        response_size = ""
    if (stderr_path := folder / f"{ident}.stderr.txt").exists():
        stderr_path = str(stderr_path)
    else:
        stderr_path = ""
    
    command_files = sorted((f for f in folder.glob(f"{ident}.*") if f.name.endswith(".commands.ps1.txt")), key=lambda x: x.name)
    if command_files:
        command_paths = "|".join(str(f) for f in command_files)
    else:
        command_paths = ""

    return [ident, prompt_path, response_path, response_size, stderr_path, command_paths]
