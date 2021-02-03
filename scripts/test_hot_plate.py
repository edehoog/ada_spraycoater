import time
from arduino_controller import DumbHotPlate
import matplotlib.pyplot as plt

def spray_script(sc):
    print("Start DumbHotPlate test")
    dhp = DumbHotPlate(sc._controllers["arduino"], sc._controllers["nidaq"])
    dhp.set_temp(40)

    plt.ion()
    fig = plt.figure()
    ax = fig.add_subplot(111)
    start_time = time.time()
    xs = [time.time() - start_time]
    mapped = [0]
    surface = [0]
    s_line, = ax.plot(xs, surface, color='k', label='Surface')
    m_line, = ax.plot(xs, mapped, color='r', label='Mapped')
    ax.legend()
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Temperature (deg C)")
    fig.canvas.draw()
    while True:
        xs.append(time.time() - start_time)
        mapped.append(dhp.surface_mapped)
        surface.append(dhp.surface_temperature)
        # only keep most recent 50 points
        for l in [xs, mapped, surface]:
            while len(l) > 50:
                l.pop(0)
        s_line.set_xdata(xs)
        s_line.set_ydata(surface)
        m_line.set_xdata(xs)
        m_line.set_ydata(mapped)
        ax.relim()
        ax.autoscale()
        fig.canvas.draw()
        print(f"Surface: {dhp.surface_temperature:.2f}, "
              f"Surface mapped:{dhp.surface_mapped:.2f}, "
              f"Internal:{dhp.internal_temperature:.2f}, "
              f"Internal mapped:{dhp.internal_mapped:.2f}, "
              f"PID: {dhp.duty_cycle:.2f}")
        time.sleep(1)
    # for i in range(20):
    #     new_temp = 20 + i*10
    #     dhp.set_temp(new_temp)
    #     while dhp.temperature < new_temp:
    #         print(f"Setpoint:{new_temp}, current temperature:{dhp.temperature}, 'mapped temperature':{dhp.temperature_mapped}")
    #         time.sleep(1)