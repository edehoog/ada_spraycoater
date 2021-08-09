import threading
import time
import logging

logger = logging.getLogger(__name__)

class RepeatTimer(threading.Timer):
    def run(self):
        while not self.finished.wait(self.interval):
            self.function(*self.args, **self.kwargs)

class StatusIndicator():
    def __init__(self, spraycoater, polling_period=1):
        self.last_status = None
        if spraycoater is None:
            logger.info(f"StatusIndicator expected argument for spraycoater, got {spraycoater}.")
            return
        else:
            self.spraycoater = spraycoater
            self.check_status_timer = RepeatTimer(polling_period, self._check_status)
            self.check_status_timer.start()

    def _check_status(self):
        try:
            status = self.spraycoater.get_status_update()
            if self.last_status != status:
                logger.info(f"Status changed to: {status}.")
            self.last_status = status
        except Exception as e:
            logger.info(e)