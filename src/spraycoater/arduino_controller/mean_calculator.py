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
        # logger.info(f"new_num: {new_num}")
        old_mean = self.mean
        old_var_counter = self.var_counter
        self.increment_n()
        new_mean = self.calculate_mean(new_num=new_num, old_mean=old_mean)
        self.calculate_var_counter(new_num=new_num, old_mean=old_mean, new_mean=new_mean, old_var_counter=old_var_counter)
        return self.mean

    def calculate_var_counter(self, new_num=0, old_mean=0, new_mean=0, old_var_counter=0):
        self.var_counter = old_var_counter + (new_num-old_mean)*(new_num-new_mean)
        # logger.info(f"var_counteriance: {self.var_counter}")
        return self.var_counter

    def calculate_mean(self, new_num=0, old_mean=0):
        self.mean = old_mean + (new_num-old_mean)/self.n
        return self.mean

    def increment_n(self):
        self.n += 1

    def reset(self):
        if self.timer is not None:
            self.timer.cancel()
        self.mean = 0
        self.n = 0
        self.var_counter = 0  # An intermediate value that allows computation of variance online,
                              # without the need to keep track of all previous sampled values.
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

    @property
    def std_dev(self):
        return np.sqrt(self.var_counter/(self.n-1))
