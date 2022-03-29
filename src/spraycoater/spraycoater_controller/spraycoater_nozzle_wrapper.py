from .spraycoater_motion_wrapper import SpraycoaterMotionWrapper
from .spraycoater_arduino_wrapper import SpraycoaterArduinoWrapper
# from src.spraycoater.tools.dicts_lists import arduino_digital_device_to_id, \
#                               arduino_analog_device_to_id
from .dicts_lists import generator_power_map
from .point import Point, NozzlePoint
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
import logging
logger = logging.getLogger(__name__)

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
        self.motors = motors
        SpraycoaterMotionWrapper.__init__(self, self.motors)
        self.is_extended = False
        self.retract()

    def block_with_light_curtain(func):
        def wrapper(self, *args, **kwargs):
            logger.info("Check for light curtain before performing task.")
            while not self.arduino.read_light_curtain():
                time.sleep(1)
                logger.info("Light curtain is blocked.")
            logger.info("Light curtain is clear, performing task.")
            func(self, *args, **kwargs)
        return wrapper

    def coord_to_motor_point(self, in_point):
        """
        Convert from an NozzlePoint (xyz) to a Point (xyz).
        If it is already a Point
        """
        if isinstance(in_point, NozzlePoint):
            return in_point.as_point()
        else:
            return in_point

    def move_to(self,
                point=None,
                wait_until_idle=False,
                safe=True):
        """
        Wrapped version of SpraycoaterMotionWrapper's move_to(), handles xyz points.
        """
        if isinstance(point, NozzlePoint):
            motor_point = point.as_point()
        else:
            motor_point = point
        SpraycoaterMotionWrapper.move_to(self,
                                         point=motor_point,
                                         wait_until_idle=wait_until_idle,
                                         safe=safe)

    def move_by(self,
                point=None,
                wait_until_idle=False,
                safe=True):
        """
        Wrapped version of SpraycoaterMotionWrapper's move_by().
        Handles the z-component of moving motors.
        """
        if isinstance(point, NozzlePoint): # xyz representation, change to xyzz1z2
            # Convert the current Point to a NozzlePoint
            current_location_np = NozzlePoint(SpraycoaterMotionWrapper.get_current_point(self))
            # add the move_by amount
            final_location_np = current_location_np + point
            # move to the new NozzlePoint
            SpraycoaterMotionWrapper.move_to(self,
                                             point=final_location_np.as_point(),
                                             wait_until_idle=wait_until_idle,
                                             safe=safe)            # Use the Z-axis movement first.
        else:
            motor_point = point
            SpraycoaterMotionWrapper.move_by(self,
                                             point=motor_point,
                                             wait_until_idle=wait_until_idle,
                                             safe=safe)


    # @block_with_light_curtain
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

    def set_shroud_air_flow(self, flow_rate, type="%"):
        logger.info(f"Setting shroud air flow to {flow_rate} {type}")
        if type == "%":
            # Set power as a percentage of total possible power.
            flow_rate = (flow_rate/100)*255
        elif type == "mL/min":
            logger.info("mL/min not implemented for set_shroud_air_flow yet. Need a lookup table!")
            flow_rate = 0
        self.arduino.set_pwm(id=arduino_analog_device_to_id["shroud_prop_valve"], pwm_val=flow_rate)

    # @block_with_light_curtain
    def spray_on(self, power, type="%", air_flow_rate=100):
        self.trigger_on()
        self.set_generator_power(power,type=type)
        if air_flow_rate >= 0:
            self.set_shroud_air_flow(air_flow_rate, type="%")
        else:
            self.air_on()

    def spray_off(self):
        self.air_off()
        self.set_shroud_air_flow(0, type="%")
        self.set_generator_power(0, type="%")
        self.trigger_off()
