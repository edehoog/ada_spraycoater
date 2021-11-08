from simple_pid import PID as pid_control

try:
    from src.spraycoater.tools.dicts_lists import arduino_analog_device_to_id, arduino_digital_device_to_pin
except ModuleNotFoundError as e:
    from spraycoater.tools.dicts_lists import arduino_analog_device_to_id, arduino_digital_device_to_pin

import time
import numpy as np
import threading
import os
import logging
import keyboard

logger = logging.getLogger(__name__)

CALIBRATION_OFFSET_POLY = np.poly1d([ 4.18522519E-6,
                                      -1.33977538E-3,
                                      1.50966991E-1,
                                      -2.61330053E0])


class DumbHotPlate():
    def __init__(self, arduino_controller, nidaq_controller, save_file_path):
        self.max_data_queue_length = 20
        self.ard = arduino_controller
        self.nidaq = nidaq_controller
        self._start_time = self.nidaq._start_time
        # self.temp_pid = pid_control(0.08, 0.00005, 0.3, setpoint=0, output_limits=(-0.2, 1.))
        # self.temp_pid = pid_control(0.05, 0.00004, 0.75, setpoint=0, output_limits=(-0.2, 1.))
        # self.temp_pid = pid_control(0.2, 0.00004, 5, setpoint=0, output_limits=(-0.2, 1.))
        # self.temp_pid = pid_control(0.2, 0.0004, 0.3, setpoint=0, output_limits=(-0.2, 1.)) PID conditions up to 20211108. Oscillations of ~15C
        self.temp_pid = pid_control(0.2, 0.0015, 0.05, setpoint=0, output_limits=(-0.2, 1.))
        self.ramp_pid = pid_control(10, 0, 0, setpoint=0, output_limits=(-0.2, 1.))
        # self.target_temp = 20
        # self.target_ramp = 20
        self.mode = "temp"
        self.data_queue = []
        self.control_index = 3 # Using TC index 3 (3 = hot plate thermocouple)
        self.monitor_index = 2 # Using TC index 2 (2 = glass slide thermocouple)
        self.duty_cycle = 0
        self.enable_air_cooling = False
        self.ramp_temp_reached = False

        if save_file_path is None:
            self.temp_file = open(f"saved_data/data/hotplate.csv", "w+")
        else:
            path = os.path.join(save_file_path, "hotplate.csv")
            self.temp_file = open(path, "w+")
        # self.temp_file = open(f"saved_data/hot_plate/dumbhotplate_{time.strftime('%Y%m%d_%H%M%S')}.txt", "w+")
        # save_str = "time," + "sec_from_start," + "temp_setpoint," + "ramp_setpoint," + "surface_temp," + "surface_ramp"
        # save_str = "time," + "sec_from_start," + "temp_setpoint," + "ramp_setpoint," + "surface_temp," + "surface_ramp"
        save_strs = ["time", "sec_from_start",
                     "temp_setpoint", "ramp_setpoint",
                     "surface_temp", "surface_ramp",
                     "monitor_temp",
                     "temp_p", "temp_i", "temp_d",
                     "ramp_p", "ramp_i", "ramp_d",
                     "duty_cycle",
                     "temp_p_val", "temp_i_val", "temp_d_val",
                     "ramp_p_val", "ramp_i_val", "ramp_d_val",
                     ]
        save_str = ",".join(save_strs)
        save_str += "\n"
        self.temp_file.write(save_str)
        self.temp_file.flush()

        self.worker = threading.Thread(target=self.worker_loop, daemon=True)
        self.worker.start()
        self.ramp_thread_cancel = False
        self.go_to_temp_thread = None

    def save_measurement_to_file(self):
        saved_terms = []
        saved_terms.append(time.strftime("%Y%m%d_%H%M%S")) # Current time as string
        saved_terms.append(self.time_since_start)

        saved_terms.append(self.temp_pid.setpoint)
        saved_terms.append(self.ramp_pid.setpoint)
        saved_terms.append(self.surface_temperature)
        saved_terms.append(self.heating_rate)
        saved_terms.append(self.monitor_temperature)
        saved_terms.append(self.temp_pid.Kp)
        saved_terms.append(self.temp_pid.Ki)
        saved_terms.append(self.temp_pid.Kd)
        saved_terms.append(self.ramp_pid.Kp)
        saved_terms.append(self.ramp_pid.Ki)
        saved_terms.append(self.ramp_pid.Kd)
        saved_terms.append(self.duty_cycle)
        saved_terms.append(self.temp_pid._proportional)
        saved_terms.append(self.temp_pid._integral)
        saved_terms.append(self.temp_pid._derivative)
        saved_terms.append(self.ramp_pid._proportional)
        saved_terms.append(self.ramp_pid._integral)
        saved_terms.append(self.ramp_pid._derivative)

        saved_terms = map(str, saved_terms)
        saved_str = ",".join(saved_terms) + "\n"
        self.temp_file.write(saved_str)
        self.temp_file.flush()
        # time.sleep(0.5)

    def cooling_on(self):
        self.ard.set_pin_low(arduino_digital_device_to_pin["air_blade_solenoid"])

    def cooling_off(self):
        self.ard.set_pin_high(arduino_digital_device_to_pin["air_blade_solenoid"])

    def set_temp(self, temp_setpoint):
        self.temp_pid.setpoint = temp_setpoint

    def set_ramp(self, ramp_setpoint):
        self.ramp_pid.setpoint = ramp_setpoint

    def go_to_temp(self, target_temp, temp_eps, ramp, enable_air_cooling):
        self.mode = "ramp"
        self.ramp_pid.reset()
        self.temp_pid.reset()
        self.set_temp(target_temp)
        self.ramp_temp_reached = False
        if self.go_to_temp_thread is not None:
            # New heating request, cancel the previous one and start another one.
            self.ramp_thread_cancel = True
            self.go_to_temp_thread.join()
            self.ramp_temp_reached = False
            self.ramp_thread_cancel = False
        self.go_to_temp_thread = threading.Thread(target=self._go_to_temp, args=(target_temp, temp_eps, ramp, enable_air_cooling))
        self.go_to_temp_thread.start()
        self.ramp_thread_cancel = False

    def _go_to_temp(self, target_temp, temp_eps, ramp, enable_air_cooling=True):
        # First ramp towards the temperature setpoint
        logger.info(f"Starting ramp towards {target_temp} from {self.surface_temperature}, will switch to temp control when within {temp_eps} deg C.")
        logger.info(f"Hold CTRL+ALT+Y to skip temperature wait.")
        self.mode = "ramp"
        self.enable_air_cooling = enable_air_cooling
        while abs(target_temp - self.surface_temperature) > temp_eps:
            if self.ramp_thread_cancel:
                break
            if keyboard.is_pressed("ctrl+alt+y"):
                logger.info("Wait for temp overridden.")
                break
            # if target_temp < self.surface_temperature:
            #     self.set_ramp(-10)
            # else:
            #     self.set_ramp(10)
            if target_temp < self.surface_temperature:
                self.set_ramp(-abs(ramp))
            else:
                self.set_ramp(abs(ramp))

        self.enable_air_cooling = False
        # Can now go back to temperature mode
        self.mode = "temp"
        logger.info(f"Current temp: {self.surface_temperature}. Switching back to temperature control.")
        self.temp_pid.reset()
        if not self.ramp_thread_cancel:
            self.ramp_temp_reached = True

    def shut_off(self):
        self.mode = "off"
        self.duty_cycle = 0
        self.cooling_off()

    def worker_loop(self):
        while True:
            module, data, _time = self.temp_measurement()
            if self.mode == "temp":
                self.update_temp_pid()
            elif self.mode == "ramp":
                self.update_ramp_pid()
            else:
                self.shut_off()
            self.update_led_indicator()
            self.save_measurement_to_file()
            time.sleep(0.1)

    def update_led_indicator(self):
        surface_temp = self.surface_temperature
        red_component = min(100, max(0, 2*surface_temp - 100))
        blue_component = 100 - red_component
        self.ard.set_leds(int(red_component), 0, int(blue_component), 0)
        # logger.info(f"{red_component}, {blue_component}")

    def add_to_queue(self, meas):
        """
        Add the latest temperature data to the data queue so that heating rates can be calculated.
        """
        _, data, time_ = meas
        data_set = {"data": data, "time": time_}
        self.data_queue.append(data_set)
        if len(self.data_queue) > self.max_data_queue_length:
            self.data_queue.pop(0)

    def temp_measurement(self):
        meas = self.nidaq.take_temp_measurement(save=True)
        self.add_to_queue(meas)
        return meas

    def update_temp_pid(self):
        measured_temp = self.surface_temperature

        self.duty_cycle = self.temp_pid(measured_temp)
        self.set_duty_cycle(self.duty_cycle)

    def update_ramp_pid(self):
        self.duty_cycle = self.ramp_pid(self.heating_rate)
        self.set_duty_cycle(self.duty_cycle)

    def set_duty_cycle(self, duty_cycle):
        """
        Converts duty cycle from 0-1 to 0-255, and sends the command to the Arduino.
        """
        if duty_cycle < 0 and self.enable_air_cooling:
            self.cooling_on()
        else:
            self.cooling_off()
        pwm_val = min(max(0, duty_cycle), 1)
        self.ard.set_pwm(arduino_analog_device_to_id["hot_plate"], int(pwm_val*255))

    @property
    def heating_rate(self):
        if len(self.data_queue) >= 2:
            old_data = self.data_queue[0]
            new_data = self.data_queue[-1]
            new_temp = new_data["data"][self.control_index]
            old_temp = old_data["data"][self.control_index]
            return (new_temp - old_temp) / (new_data["time"] - old_data["time"])
        else:
            return 0.0

    @property
    def surface_temperature(self):
        if self.data_queue:
            return self.data_queue[-1]["data"][self.control_index]
        else:
            return 0.0

    @property
    def monitor_temperature(self):
        if self.data_queue:
            return self.data_queue[-1]["data"][self.monitor_index]
        else:
            return 0.0

    @property
    def surface_mapped(self):
        temp = self.surface_temperature
        return temp + CALIBRATION_OFFSET_POLY(temp)

    @property
    def monitor_mapped(self):
        temp = self.surface_temperature
        return temp + CALIBRATION_OFFSET_POLY(temp)

    @property
    def time_since_start(self):
        return time.time() - self._start_time
