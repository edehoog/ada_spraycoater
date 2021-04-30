import nidaqmx
from nidaqmx import Task
from collections import defaultdict
import time
import logging

logger = logging.getLogger(__name__)

class NIDAQController():
    def __init__(self):
        """
        Constructor for the NIDAQController.
        Will create separate tasks for each measurement type (thermal, electric current, etc.).
        Measurements will also be saved to their own individual data save slots.
        """
        self._start_time = time.time()
        self.tasks = {}
        self.num_saved_points = 5
        self.saved_data = defaultdict(lambda: defaultdict(list))
        #Initialise the NIDAQ system
        self.system = nidaqmx.system.System.local()
        logger.info("{} devices detected.".format(len(self.system.devices)))
        logger.info("NIDAQ modules detected: {}".format(self.system.devices))
        #Can use one big task to take care of all measurements from the entire DAQ,
        #but should probably separate tasks to take care of a single card each.

        task = Task()
        task.ai_channels.add_ai_thrmcpl_chan("cDAQ9188-1B5782AMod3/ai0:3",
                                             name_to_assign_to_channel="thermocouples",
                                             max_val=350, min_val=0,
                                             units=nidaqmx.constants.TemperatureUnits.DEG_C,
                                             thermocouple_type=nidaqmx.constants.ThermocoupleType.K)
        self.tasks["thermocouple"] = task
        # Take a dummy measurement, and format the data list for the number of points received from this measurement.
        _, data, __ = self.take_temp_measurement()
        self.saved_data["thermocouple"]["measurement"] = [[] for _ in range(len(data))]

        self.temp_file = open(f"saved_data/hot_plate/{time.strftime('%Y%m%d_%H%M%S')}.txt", "w+")
        save_str = "time," + "sec_from_start," + ",".join(["temperature{}(C)".format(i) for i in range(len(data))])
        save_str += "\n"
        self.temp_file.write(save_str)
        self.temp_file.flush()


        # task = Task()
        # task.ai_channels.add_ai_current_chan("cDAQ9188-1B5782AMod1/ai0:7")
        # task.ai_channels.add_ai_current_chan("cDAQ9188-1B5782AMod2/ai0:7")
        # self.tasks["current"] = task
        # _, data_length, __ = self.take_current_measurement()
        self.saved_data["current"]["measurement"] = [[] for _ in range(len(data))]



    def __del__(self) -> None:
        """
        Destructor to ensure that all tasks are closed.
        """
        logger.debug("NIDAQ file closed.")
        for task in self.tasks.values():
            task.close()
        logger.debug("NIDAQ tasks closed.")

    def save_measurement(self, measurement):
        """
        Save the measurement to the local dict, making sure to save the time as well.
        """
        module, meas, time_ = measurement
        # Get currently saved data
        saved_data = self.saved_data[module]

        # if module == "thermocouple":
        #     # filename = os.path.join("logs", time.strftime("%Y%m%d_%H%M%S") +".txt")
        #     # f = open(f"saved_data/{time.strftime('%Y%m%d_%H%M%S')}.txt", "a+")
        #     # self.temp_file.write("{} {}\n".format(meas, time.ctime()))
        #     # self.temp_file.flush()
        #     saved_terms = []
        #     saved_terms.append(time.strftime("%Y%m%d_%H%M%S")) # Current time as string
        #     saved_terms.append(self.time_since_start)
        #     # data = [item for sublist in meas for item in sublist] #flatten the data list
        #     saved_terms = saved_terms + list(map(str, meas))
        #     saved_terms = map(str, saved_terms)
        #     saved_str = ",".join(saved_terms) + "\n"
        #     self.temp_file.write(saved_str)
        #     self.temp_file.flush()
        #     time.sleep(0.5)

        # Save the time data, keeping only the self.num_saved_points most recent samples
        # Time samples only have 1 data point per sample.
        saved_data["time"].append(time_)
        saved_data["time"] = saved_data["time"][-self.num_saved_points:]
        # Save the measurement data, keeping only the self.num_saved_points most recent samples
        # Measurement samples can have mutliple data points per sample.
        for i, m in enumerate(meas):
            saved_data["measurement"][i].append(m)
            saved_data["measurement"][i] = saved_data["measurement"][i][-self.num_saved_points:]

    def save_measurement_to_file(self, measurement):
        module, meas, time_ = measurement

        if module == "thermocouple":
            saved_terms = []
            saved_terms.append(time.strftime("%Y%m%d_%H%M%S")) # Current time as string
            saved_terms.append(self.time_since_start)
            # data = [item for sublist in meas for item in sublist] #flatten the data list
            saved_terms = saved_terms + list(map(str, meas))
            saved_terms = map(str, saved_terms)
            saved_str = ",".join(saved_terms) + "\n"
            self.temp_file.write(saved_str)
            self.temp_file.flush()
            time.sleep(0.5)

    def take_measurement(self, module):
        """
        Take a measurement, using the task keyed by module.
        """
        data = self.tasks[module].read()
        time_ = time.time()
        return [module, data, time_]

    def take_temp_measurement(self, save=False):
        """
        Convenience function to take a temperature measurement.
        """
        measurement = self.take_measurement("thermocouple")
        module, data, time_ = measurement
        if save:
            self.save_measurement_to_file(measurement)
        return measurement

    def get_temp_data(self):
        """ Return the temperature saved data. """
        return self.saved_data["thermocouple"]

    def take_current_measurement(self):
        """ Convenience function to take a current measurement. """
        return self.take_measurement("current")

    def get_data(self):
        """ Return the electric current saved data. """
        return self.saved_data

    @property
    def time_since_start(self):
        return time.time() - self._start_time
