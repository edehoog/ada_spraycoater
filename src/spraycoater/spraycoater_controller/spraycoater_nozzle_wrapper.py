from .spraycoater_motion_wrapper import SpraycoaterMotionWrapper
from .spraycoater_arduino_wrapper import SpraycoaterArduinoWrapper
# from src.spraycoater.tools.dicts_lists import arduino_digital_device_to_id, \
#                               arduino_analog_device_to_id
from .dicts_lists import generator_power_map
# from src.spraycoater.spraycoater_controller import generator_power_map
import time
from scipy import interpolate
import numpy as np

try:
    from src.spraycoater.tools.dicts_lists import arduino_digital_device_to_id, \
                              arduino_analog_device_to_id
except ModuleNotFoundError as e:
    from spraycoater.tools.dicts_lists import arduino_digital_device_to_id, \
                              arduino_analog_device_to_id

def power_2_generator_percent(power):
    p = generator_power_map["%"]
    w = generator_power_map["w"]
    power_approx = interpolate.interp1d(p, w)
    return np.interp(power, power_approx(p), p)


class SpraycoaterNozzleWrapper(SpraycoaterArduinoWrapper,
                               SpraycoaterMotionWrapper):
    """
    Nozzle wrapper for spraycoater.
    Spraycoater will inherit this class for arduino control.
    Depends on motors and the arduino.
    Keep in mind that the relays are ACTIVE LOW.
    """
    def __init__(self, arduino=None, motors=None):
        """
        Save the handle to the Arduino, and make sure the nozzle is retracted.
        """
        self.arduino = arduino
        SpraycoaterArduinoWrapper.__init__(self, self.arduino)
        self.retract()
        self.motors = motors
        SpraycoaterMotionWrapper.__init__(self, self.motors)
        self.is_extended = False
        self.retract()

    def test(self):
        """
        Test for sanity check of Arduino.

        First extends the nozzle head.
        2 seconds later, retracts the nozzle head.
        """
        self.extend()
        time.sleep(2)
        self.retract()
        time.sleep(5)
        self.move_by(["x"], [30], ["cm"], wait_until_idle=True)
        self.move_to(["x"], [0], ["cm"], wait_until_idle=True)

    def extend(self, *args, **kwargs):
        """
        Actuate the relay to extend the nozzle out of its casing.
        """
        self.arduino.set_low(id=arduino_digital_device_to_id["nozzle_solenoid"])
        self.is_extended = True

    def retract(self, *args, **kwargs):
        """
        De-activate the relay to bring the nozzle back into its casing.
        """
        self.arduino.set_high(id=arduino_digital_device_to_id["nozzle_solenoid"])
        self.is_extended = False

    def set_generator_trigger(self, state=False):
        """
        Turn on or turn off generator trigger.
        """
        if state:
            self.trigger_on()
        else:
            self.trigger_off()

    def trigger_on(self):
        """ Activate generator trigger """
        self.arduino.set_low(id=arduino_digital_device_to_id["generator_trigger"])

    def trigger_off(self):
        """ Deactivate generator trigger """
        self.arduino.set_high(id=arduino_digital_device_to_id["generator_trigger"])

    def air_on(self):
        """ Open air solenoid """
        self.arduino.set_low(id=arduino_digital_device_to_id["air_solenoid"])

    def air_off(self):
        """ Close air solenoid """
        self.arduino.set_high(id=arduino_digital_device_to_id["air_solenoid"])

    def set_generator_power(self, power=0, type="%"):
        if type == "%":
            # Set power as a percentage of total possible power.
            power = (power/100)*255
        elif type == "v" or type == "V":
            # Set power by setting voltage. Constrain to within 0-5V
            power = min(max(power, 0), 5)/5
            power = (power/100)*255
        elif type == "w" or type == "W":
            # Set power via specification of wattage.
            power = power_2_generator_percent(power)
        self.arduino.set_pwm(id=arduino_analog_device_to_id["generator_control"], pwm_val=power)

    def spray_on(self, power, type="%"):
        # Activate ultrasonic generator
        self.nozzle.trigger_on()
        self.nozzle.set_generator_power(power,type=type)
        # activate air solenoid
        self.nozzle.air_on()

    def spray_off(self):
        self.nozzle.air_off()
        self.nozzle.set_generator_power(0, type="%")
        self.nozzle.trigger_off()
