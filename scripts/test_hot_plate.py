import time
from src.spraycoater.arduino_controller import DumbHotPlate
import matplotlib.pyplot as plt

def on_close(event):
    event.canvas.figure.axes[0].has_been_closed = True

def spray_script(sc):
    print("Start DumbHotPlate test")
    set_temp = 225

    dhp = sc.hot_plate
    # dhp = DumbHotPlate(sc._controllers["arduino"], sc._controllers["nidaq"])
    dhp.set_temp(0)
    # sc.wait_for_temp(desired_temp=200)
    # self.hot_plate.go_to_temp(target_temp=desired_temp, temp_eps=temp_eps, ramp=10, enable_air_cooling=self.use_air_blade)
    # dhp.go_to_temp(target_temp=200, temp_eps=5, ramp=10, enable_air_cooling=True)
    plt.ion()
    fig = plt.figure()
    ax = fig.add_subplot(111)
    ax.has_been_closed = False
    fig.canvas.mpl_connect('close_event', on_close)
    start_time = time.time()
    xs = [time.time() - start_time]
    monitor = [0]
    surface = [0]
    s_line, = ax.plot(xs, surface, color='k', label='Control')
    m_line, = ax.plot(xs, monitor, color='r', label='Monitor')
    ax.legend()
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Temperature (deg C)")
    fig.canvas.draw()
    f = open("saved_data/hot_plate_test.txt", "w+")
    save_str = "sec_from_start,surface_temp,monitor_temp"
    save_str += "\n"
    f.write(save_str)

    # while True:
    while not ax.has_been_closed:
        xs.append(time.time() - start_time)
        monitor.append(dhp.monitor_temperature)
        surface.append(dhp.surface_temperature)
        # only keep most recent 50 points
        for l in [xs, monitor, surface]:
            while len(l) > 50:
                l.pop(0)
        s_line.set_xdata(xs)
        s_line.set_ydata(surface)
        m_line.set_xdata(xs)
        m_line.set_ydata(monitor)
        ax.relim()
        ax.autoscale()
        fig.canvas.draw()
        plt.pause(0.005)
        print(f"Surface: {dhp.surface_temperature:.2f}, "
              f"Monitor:{dhp.monitor_temperature:.2f}, "
              f"Setpoint:{dhp.temp_pid.setpoint:.2f}, "
              f"PID: {dhp.duty_cycle:.2f}")
        time_since_start = time.time() - start_time
        time_since_start_str = str(time_since_start) + ","
        temp_str = ",".join([str(dhp.surface_temperature), str(dhp.monitor_temperature)])
        f.write(time_since_start_str + temp_str + "\n")
        f.flush()
        time.sleep(1)

        # adding a script that ramps the hotplate to max power for 3 hours and then brings it back down
        if time_since_start > 60: # greater than 1 min
            if time_since_start < (60*60*3 + 60): # less than 5 hours
                dhp.set_temp(set_temp)
            else:
                dhp.set_temp(0)

    print("Shutting off hotplate.")
    dhp.shut_off()
