import nidaqmx.system
import time
import matplotlib.pyplot as plt
import sys

system = nidaqmx.system.System.local()
print(system.driver_version)

for device in system.devices:
    print(device)

device = system.devices['cDAQ9188-1B5782A']
print(device == nidaqmx.system.Device('cDAQ9188-1B5782A'))
print(device.ai_physical_chans)

with nidaqmx.Task() as task:
    task.ai_channels.add_ai_current_chan("cDAQ9188-1B5782AMod1/ai0",
                                         min_val = -1E-6, max_val = 1E-6,
                                         name_to_assign_to_channel="current",
                                         units=nidaqmx.constants.CurrentUnits.AMPS)
    task.ai_channels.add_ai_thrmcpl_chan("cDAQ9188-1B5782AMod3/ai0:1",
                                         name_to_assign_to_channel="thermocouples",
                                         max_val=350, min_val=0,
                                         units=nidaqmx.constants.TemperatureUnits.DEG_C,
                                         thermocouple_type=nidaqmx.constants.ThermocoupleType.N)

    t = time.time()
    data = task.read()
    print(time.time() - t)
    print(data)

sys.exit()

with nidaqmx.Task() as task:
    task.ai_channels.add_ai_thrmcpl_chan("cDAQ9188-1B5782AMod3/ai0:1",
                                         name_to_assign_to_channel="thermocouples",
                                         max_val=350, min_val=0,
                                         units=nidaqmx.constants.TemperatureUnits.DEG_C,
                                         thermocouple_type=nidaqmx.constants.ThermocoupleType.N)
    start_time = time.time()
    x = []

    ys = [[] for _ in range(2)]
    plt.ylim(10, 40)
    plt.title("Thermocouple measurement from NI 9211 via NI cDAQ-9188")
    plt.ylabel("Temperature (deg C)")
    plt.xlabel("Time (s)")
    for _ in range(10):
        data = task.read(number_of_samples_per_channel=1)
        print(data)
        for i, d in enumerate(data):
            ys[i].append(d)
        # y.append(data)
        x.append(time.time() - start_time)
        plt.plot(x, ys[0], c="k", marker="o")
        plt.plot(x, ys[1], c="r", marker="x")
        plt.draw()
        plt.pause(0.3)
        # plt.show()
    plt.show()
