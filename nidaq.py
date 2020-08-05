import nidaqmx.system
import time
import matplotlib.pyplot as plt

system = nidaqmx.system.System.local()
print(system.driver_version)

for device in system.devices:
    print(device)

device = system.devices['cDAQ9188-1B5782A']
print(device == nidaqmx.system.Device('cDAQ9188-1B5782A'))
print(device.ai_physical_chans)

with nidaqmx.Task() as task:
    task.ai_channels.add_ai_thrmcpl_chan("cDAQ9188-1B5782AMod3/ai0",
                                         name_to_assign_to_channel="thermo0",
                                         max_val=350, min_val=0,
                                         units=nidaqmx.constants.TemperatureUnits.DEG_C,
                                         thermocouple_type=nidaqmx.constants.ThermocoupleType.N)
    start_time = time.time()
    x = []
    y = []
    plt.ylim(10, 40)
    plt.title("Thermocouple measurement from NI 9211 via NI cDAQ-9188")
    plt.ylabel("Temperature (deg C)")
    plt.xlabel("Time (s)")
    for _ in range(10):
        data = task.read(number_of_samples_per_channel=1)
        print(data)
        y.append(data)
        time.sleep(0.3)
        x.append(time.time() - start_time)
        plt.plot(x, y, c="k", marker="o")
        plt.draw()
        plt.pause(0.001)
        # plt.show()
    plt.show()
