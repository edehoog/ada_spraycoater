from simple_pid import PID as pid_control
from tools.dicts_lists import arduino_analog_device_to_pin

CALIBRATION_OFFSET_POLY = np.poly1d([ 4.18522519E-6,
                                      -1.33977538E-3,
                                      1.50966991E-1,
                                      -2.61330053E0])

class DumbHotPlate():
    def __init__(self, arduino_controller, nidaq_controller):
        self.hot_plate_pin = 9
        self.ard = arduino_controller
        self.nidaq = nidaq_controller
        self.temp_pid = pid_control(0.08, 0.00005, 0.3, setpoint=0, output_limits=(-0.2, 1.))
        self.ramp_pid = pid_control(1, 0.0001, 0.01, setpoint=0, output_limits=(-0.2, 1.))

    def update_temp_pid(self):
        meas = self.nidaq.take_temp_measurement()
        measured_temp = meas[1][0]

        duty_cycle = self.temp_pid(measured_temp)
        self.ard.set_pwm(arduino_analog_device_to_pin["hot_plate"], int(duty_cycle*255))
