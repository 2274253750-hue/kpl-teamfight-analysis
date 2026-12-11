def my_ticket(directory):
    import pathlib
    import os
    from datetime import datetime
    import time

    timestamp = time.time_ns()
    pid = os.getpid()
    filename = f"{timestamp:020d}-{pid}.ticket"
    path = directory / filename
    path.touch(exist_ok=False)
    return path
