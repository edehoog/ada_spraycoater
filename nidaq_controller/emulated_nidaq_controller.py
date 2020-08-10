from collections import defaultdict
import time
import random

class EmulatedNIDAQController():
    def __init__(self):
        self.tasks = {}
        self.num_saved_points = 5

        self.saved_data = defaultdict(lambda: defaultdict(list))

        _, data_length, __ = self.take_temp_measurement()
        self.saved_data["thermocouple"]["measurement"] = [[] for _ in range(len(data_length))]

    def take_temp_measurement(self):
        return ["thermocouple", [50*random.random(), 50*random.random()], time.time()]

    def save_measurement(self, measurement):
        module, meas, time_ = measurement
        #get currently saved data
        saved_data = self.saved_data[module]
        containers = {}
        containers["time"] = saved_data["time"]
        containers["time"].append(time_)
        saved_data["time"] = containers["time"][-self.num_saved_points:]
        containers["measurement"] = saved_data["measurement"]
        for i, m in enumerate(meas):
            containers["measurement"][i].append(m)
            saved_data["measurement"][i] = containers["measurement"][i][-self.num_saved_points:]

    def get_temp_data(self):
        return self.saved_data["thermocouple"]
