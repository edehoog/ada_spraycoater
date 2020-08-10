# from nidaq import system
# import nidaqmx.system
import nidaqmx
from nidaqmx import Task
from collections import defaultdict
import time

class NIDAQController():
    def __init__(self):
        self.tasks = {}
        self.num_saved_points = 5

        self.saved_data = defaultdict(lambda: defaultdict(list))
        #Initialise the NIDAQ system
        self.system = nidaqmx.system.System.local()
        print("{} devices detected.".format(len(self.system.devices)))
        print("NIDAQ modules detected: {}".format(self.system.devices))
        #Can use one big task to take care of all measurements from the entire DAQ,
        #but should probably separate tasks to take care of a single card each.

        task = Task()
        task.ai_channels.add_ai_thrmcpl_chan("cDAQ9188-1B5782AMod3/ai0:1",
                                             name_to_assign_to_channel="thermocouples",
                                             max_val=350, min_val=0,
                                             units=nidaqmx.constants.TemperatureUnits.DEG_C,
                                             thermocouple_type=nidaqmx.constants.ThermocoupleType.N)
        self.tasks["thermocouple"] = task
        _, data_length, __ = self.take_temp_measurement()
        self.saved_data["thermocouple"]["measurement"] = [[] for _ in range(len(data_length))]

    def __del__(self) -> None:
        """
        Destructor to ensure that all tasks are closed.
        """
        for task in self.tasks.values():
            task.close()
        print("NIDAQ tasks closed.")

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


    def take_measurement(self, module):
        """
        Take a measurement, using the task keyed by module.
        """
        data = self.tasks[module].read()
        time_ = time.time()
        return [module, data, time_]

    def take_temp_measurement(self):
        return self.take_measurement("thermocouple")

    def get_temp_data(self):
        return self.saved_data["thermocouple"]
