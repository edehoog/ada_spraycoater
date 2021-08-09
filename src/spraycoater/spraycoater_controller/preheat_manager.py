from queue import SimpleQueue
import threading
import time
import logging

logger = logging.getLogger(__name__)


class RepeatTimer(threading.Timer):
    def run(self):
        while not self.finished.wait(self.interval):
            self.function(*self.args, **self.kwargs)

class PreheatManager(SimpleQueue):
    def __init__(self, spraycoater=None, polling_period=3, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if None in [spraycoater]:
            logger.info(f"PreheatManager expected argument for spraycoater, got {spraycoater}.")
            return
        else:
            self.spraycoater = spraycoater
            self.check_idle_timer = RepeatTimer(polling_period, self._check_idle_and_preheat)
            self.check_idle_timer.start()

    def put(self, item, *args, **kwargs):
        logger.info(f"Adding {item} to the preheat queue. Queue will have {self.qsize()+1} items.")
        super().put(item)

    def _check_idle_and_preheat(self):
        try:
            # Only perform action if idle and non-empty queue.
            # logger.info("Checking for idle...")
            status = self.spraycoater.get_status_update()
            logger.info(f"Got {status} for status")
            # logger.info(f"")
            if status == "Idle" and not self.empty():
                target_temp = float(self.get_nowait())
                logger.info(f"Starting preheat toward {target_temp}")
                self.spraycoater.preheat(target_temp)
                self.spraycoater.set_status_update("Preheating")
            else:
                # logger.info(f"Status left unchanged, status: {status}, self.empty(): {self.empty()}")
                return
        except Exception as e:
            logger.info(e)



if __name__ == "__main__":
    from random import random
    from unittest.mock import MagicMock
    logging.basicConfig(level=logging.INFO)

    def get_status_update():
        if random() < .5:
            return "Idle"
        else:
            return "Busy af"

    sc = MagicMock()
    sc.get_status_update = get_status_update

    pm = PreheatManager(spraycoater=sc)
    time.sleep(10)

    for i in range(5):
        pm.put(i*100)
    # while not pm.empty():
    #     print(pm.get_nowait())
