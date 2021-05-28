import nidaqmx
from nidaqmx import Task
from nidaqmx.stream_readers import AnalogMultiChannelReader
from collections import defaultdict
import numpy as np
import time
import logging
import os


logger = logging.getLogger(__name__)

class NIDAQJITController():
    def __init__(self, start_time=None, save_file_path=None):
        """
        Constructor for the NIDAQController.
        Will create separate tasks for each measurement type (thermal, electric current, etc.).
        Measurements will also be saved to their own individual data save slots.
        """
        self.save_data_path = save_file_path
        if start_time is None:
            self._start_time = time.time()
        else:
            self._start_time = start_time
        self.tasks = {}
        # self.save_file_path = save_file_path
        self.num_saved_points = 5
        self.saved_data = defaultdict(lambda: defaultdict(list))
        #Initialise the NIDAQ system
        self.system = nidaqmx.system.System.local()
        logger.info("{} devices detected.".format(len(self.system.devices)))
        logger.info("NIDAQ modules detected: {}".format(self.system.devices))

        _, data, __ = self.take_temp_measurement(save=False)
        self.saved_data["thermocouple"]["measurement"] = [[] for _ in range(len(data))]

    def save_measurement(self, module, meas, time_):
        """
        Save the measurement to the local dict, making sure to save the time as well.
        """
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

    def take_temp_measurement(self, save=False):
        with Task() as task:
            number_of_samples = 5
            number_of_channels = 4
            task.ai_channels.add_ai_thrmcpl_chan(f"cDAQ9188-1B5782AMod3/ai0:{number_of_channels-1}",
                                                 name_to_assign_to_channel="thermocouples",
                                                 max_val=350, min_val=0,
                                                 units=nidaqmx.constants.TemperatureUnits.DEG_C,
                                                 thermocouple_type=nidaqmx.constants.ThermocoupleType.K)
            reader = AnalogMultiChannelReader(task.in_stream)
            read_array = np.zeros((number_of_channels, number_of_samples), dtype=np.float64)
            reader.read_many_sample(read_array,
                                    number_of_samples_per_channel=number_of_samples,
                                    timeout=10)
            means = [np.mean(i) for i in read_array]
            if save:
                self.save_measurement(module="thermocouple", meas=means, time_=self.time_since_start)
            return "thermocouple", means, self.time_since_start

    @property
    def time_since_start(self):
        return time.time() - self._start_time

    @property
    def temp_data(self):
        """ Return the temperature saved data. """
        return self.saved_data["thermocouple"]

    def get_data(self):
        return self.saved_data

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(asctime)s::%(levelname)s::%(message)s')
    nc = NIDAQJITController(start_time=time.time())
    for i in range(10):
        data = nc.take_temp_measurement(save=True)
        logger.info(f"{data}")
        logger.info(f"{nc.saved_data}")
