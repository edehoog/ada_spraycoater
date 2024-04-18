import threading
import time
import logging

logger = logging.getLogger(__name__)

class RepeatTimer(threading.Timer):
    def run(self):
        while not self.finished.wait(self.interval):
            self.function(*self.args, **self.kwargs)

class PreheatTimer(threading.Timer):
    def __init__(self, interval=3600, spraycoater=None, *args, **kwargs):
        if spraycoater is None:
            logger.info(f"spraycoater argument is None")
            return
        logger.info(f"Starting PreheatTimer with interval: {interval}")
        self.interval = interval
        self.spraycoater = spraycoater
        self.interrupt_temp = 60 # degree C
        super().__init__(self.interval, self.interrupt_preheat, *args, **kwargs)
        self.start()

    def interrupt_preheat(self):
        # In case the preheat occurs for too long, set the temperature low and prevent further preheats.
        # Preheats will start again if an operation leaves the spraycoater in the "idle" state.
        self.spraycoater.preheat(self.interrupt_temp)
        self.spraycoater._set_status_update("Preheat interrupted")
        logger.info(f"Preheat operation stopped by {self.__class__.__name__} for going longer than {self.interval} seconds.")

    def cancel(self):
        logger.info(f"Another operation coming in, cancelling preheat watchdog timer.")
        super().cancel()

class StatusWatchdog():
    def __init__(self, spraycoater, polling_period=1):
        self.last_status = None
        self.preheat_timer = None
        self.max_preheat_time = 7200
        if spraycoater is None:
            logger.info(f"StatusWatchdog expected argument for spraycoater, got {spraycoater}.")
            return
        else:
            self.spraycoater = spraycoater
            self.check_status_timer = RepeatTimer(polling_period, self._check_status)
            self.check_status_timer.start()

    def _check_status(self):
        try:
            status = self.spraycoater._get_status_update()
            if self.last_status != status:
                logger.info(f"Status changed to: {status}.")
                self.check_for_new_preheat(status)
            self.last_status = status
        except Exception as e:
            logger.info(e)

    def check_for_new_preheat(self, status):
        # If starting a new preheat operation, start the preheat timer:
        if status == "Preheating":
            self.start_preheat_timer(interval=self.max_preheat_time)
        # Otherwise another operation is beginning, cancel the preheat timer.
        elif self.last_status == "Preheating":
            try:
                self.preheat_timer.cancel()
            except Exception as e:
                logger.info(e)

    def start_preheat_timer(self, interval=3600):
        self.preheat_timer = PreheatTimer(interval=interval, spraycoater=self.spraycoater)