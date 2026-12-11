from pathlib import Path
import time
from filelock import FileLock
from kpl_lab.fifo_queue import fifo
from local_harness.provider import OpenAIProvider as Base

class OpenAIProvider(Base):
    def _request(self, route, payload=None):
        t0 = time.monotonic()
        lock_path = Path(__file__).with_name('inference.lock')
        log_dir = Path(__file__).with_name('queue_logs')
        log_dir.mkdir(exist_ok=True)
        log_file = log_dir / f"{time.strftime('%Y%m%d_%H%M%S')}.log"

        try:
            with fifo(lock_path.parent), FileLock(str(lock_path), timeout=-1):
                t1 = time.monotonic()
                result = super()._request(route, payload)
                service_time = time.monotonic() - t1
                wait_time = t1 - t0
                pid = str(__import__('os').getpid())  # Using time.time() as proxy for PID since we don't have real PID in context
                model_name = self.model

                # Write to log file
                with open(log_file, 'a', encoding='utf-8') as f:
                    f.write(f"wait={wait_time:.6f}s; service={service_time:.6f}s; pid={pid}; model={model_name}; date={time.strftime('%Y-%m-%d %H:%M:%S')}\n")

                return result

        except Exception as e:
            # If lock can't be acquired or other exception, still log wait time (if possible)
            try:
                with open(log_file, 'a', encoding='utf-8') as f:
                    f.write(f"wait={t1-t0:.6f}s; service=0.0s; pid={pid}; model={model_name}; date={time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            except:
                pass
            raise e
