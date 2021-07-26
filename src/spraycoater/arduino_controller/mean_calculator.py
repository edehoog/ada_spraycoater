import time
import numpy as np
import threading
import os
import logging
logger = logging.getLogger(__name__)

class RepeatTimer(threading.Timer):
    def run(self):
        while not self.finished.wait(self.interval):
            self.function(*self.args, **self.kwargs)

class MeanCalculator():
    def __init__(self, dhp=None, polling_period=1):
        self.polling_period = polling_period
        self.dhp = dhp
        self.timer = None
        self.reset()

    def add_num(self, new_num):
        self.mean = self.mean*self.n + new_num
        self.n += 1
        self.mean /= self.n
        return self.mean

    def reset(self):
        if self.timer is not None:
            self.timer.cancel()
        self.mean = 0
        self.n = 0
        self.timer = RepeatTimer(self.polling_period, self.get_data)

    def get_data(self):
        try:
            temp = self.dhp.surface_temperature
            old_mean = self.mean
            new_mean = self.add_num(temp)
            logger.debug(f"Old mean: {old_mean}, new data: {temp}, new mean: {new_mean}")
        except Exception as e:
            logger.info(f"get_data() failed while calculating mean.")
            logger.info(e)

    def start(self):
        self.timer.start()
