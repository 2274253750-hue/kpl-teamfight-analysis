import os
import psutil
from pathlib import Path

def has_older(ticket: Path) -> bool:
    dir_name = ticket.parent.name
    ticket_name = ticket.name
    timestamp = ticket_name.split('-')[0]
    
    for f in ticket.parent.iterdir():
        if f.suffix == '.ticket' and f.name != ticket_name:
            other_timestamp = f.name.split('-')[0]
            if other_timestamp < timestamp:
                other_pid = int(f.name.split('-')[1].split('.')[0])
                if psutil.pid_exists(other_pid):
                    return True
    return False
