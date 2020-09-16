from .spraycoater_motion_wrapper import SpraycoaterMotionWrapper
from .spraycoater_arduino_wrapper import SpraycoaterArduinoWrapper

import time

class SpraycoaterNozzleWrapper(SpraycoaterArduinoWrapper,
                               SpraycoaterMotionWrapper):
    """
    Nozzle wrapper for spraycoater.
    Spraycoater will inherit this class for arduino control.
    Depends on motors and the arduino.
    Keep in mind that the relays are ACTIVE LOW.
    """
    is_extended = False
    nozzle_plunger_index = 5

    def __init__(self, arduino=None, motors=None):
        """
        Save the handle to the Arduino, and make sure the nozzle is retracted.
        """
        self.arduino = arduino
        SpraycoaterArduinoWrapper.__init__(self, self.arduino)
        self.retract()
        self.motors = motors
        SpraycoaterMotionWrapper.__init__(self, self.motors)
        self.home(wait_until_idle=True)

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

    def extend(self):
        """
        Actuate the relay to extend the nozzle out of its casing.
        """
        self.arduino.set_low(self.nozzle_plunger_index)
        self.is_extended = True

    def retract(self):
        """
        De-activate the relay to bring the nozzle back into its casing.
        """
        self.arduino.set_high(self.nozzle_plunger_index)
        self.is_extended = False


