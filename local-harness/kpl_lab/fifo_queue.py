from contextlib import contextmanager
from pathlib import Path
from kpl_lab.my_ticket import my_ticket
from kpl_lab.has_older import has_older
import time

@contextmanager
def fifo(lab: Path):
    queue_dir = lab / "queue_tickets"
    queue_dir.mkdir(exist_ok=True)
    my_ticket_path = my_ticket(queue_dir)
    my_ticket_path.touch(exist_ok=True)
    
    # 轮询是否有先到者
    while has_older(my_ticket_path):
        time.sleep(0.1)
    
    try:
        yield
    finally:
        try:
            my_ticket_path.unlink(missing_ok=True)
        except:
            pass
