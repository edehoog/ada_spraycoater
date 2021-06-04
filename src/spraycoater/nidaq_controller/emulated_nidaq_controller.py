from collections import defaultdict
import time
import random

class EmulatedNIDAQController():
    def __init__(self, start_time=None):
        self.tasks = {}
        self.num_saved_points = 5
        if start_time is None:
            self._start_time = time.time()
        else:
            self._start_time = start_time

        self.saved_data = defaultdict(lambda: defaultdict(list))

        _, data_length, __ = self.take_temp_measurement()
        self.saved_data["thermocouple"]["measurement"] = [[] for _ in range(len(data_length))]
        _, data_length, __ = self.take_current_measurement()
        self.saved_data["current"]["measurement"] = [[] for _ in range(len(data_length))]

        self.tasks = {}
        self.tasks["thermocouple"] = None
        self.tasks["current"] = None

    def take_temp_measurement(self, save=False):
        module = "thermocouple"
        data = [50*random.random(), 50*random.random(), 50*random.random(), 50*random.random()]
        time_ = time.time()
        if save:
            self.save_measurement(module=module, meas=data, time_=time_)
        return module, data, time_

    def take_current_measurement(self, save=False):
        module = "current_in"
        data = [50*random.random() for _ in range(3)]
        time_ = time.time()
        if save:
            self.save_measurement(module=module, meas=data, time_=time_)
        return module, data, time_

        # return ["current", [50*random.random() for _ in range(3)], time.time()]

    def save_measurement(self, module, meas, time_):
        # module, meas, time_ = measurement
        # Get currently saved data
        saved_data = self.saved_data[module]

        # Save the time data, keeping only the self.num_saved_points most recent samples
        # Time samples only have 1 data point per sample.
        saved_data["time"].append(time_)
        saved_data["time"] = saved_data["time"][-self.num_saved_points:]

        # Save the measurement data, keeping only the self.num_saved_points most recent samples
        # Measurement samples can have mutliple data points per sample.
        for i, m in enumerate(meas):
            saved_data["measurement"][i].append(m)
            saved_data["measurement"][i] = saved_data["measurement"][i][-self.num_saved_points:]


    @property
    def time_since_start(self):
        return time.time() - self._start_time

    def get_temp_data(self):
        return self.saved_data["thermocouple"]

    def get_current_data(self):
        return self.saved_data["current"]

    def get_data(self):
        return self.saved_data
