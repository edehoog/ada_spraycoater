import time
from .spraycoater_motion_wrapper import SpraycoaterMotionWrapper
from .spraycoater_arduino_wrapper import SpraycoaterArduinoWrapper
from .spraycoater_nozzle_wrapper import SpraycoaterNozzleWrapper
from .spraycoater_hot_plate_wrapper import SpraycoaterHotPlateWrapper
from .point import Point
from central_controller import CentralController
from tools.dicts_lists import zaber_length_units, spraycoater_maps


class SpraycoaterController(CentralController):
    """
    Controller for the Spraycoater. Don't worry about multi-threading, just make use of the is_busy signals to
    coordinate movements and actions.
    """
    nozzle = None

    def __init__(self):
        self.init_nozzle()
        self.init_hot_plate()
        # self.init_nidaq()
        self.init_arduino()
        # self.init_peristaltic()
        # self.init_motors() #This should go last, because this is when things move and might crash.

    def __del__(self):
        print("Cleaning up spraycoater.")
        self.nozzle.retract()
        self.nozzle.home(wait_until_idle=True)
        self.hot_plate.stop()

    def init_nozzle(self):
        """
        The nozzle requires the arduino to be present.
        Check if the arduino has already been initialized.
        If it hasn't, initialise it.
        """
        if "arduino" not in self.controllers:
            CentralController.init_arduino(self)
        if "motors" not in self.controllers:
            CentralController.init_motors(self)
        self.nozzle = SpraycoaterNozzleWrapper(self.controllers["arduino"], self.controllers["motors"])

    def init_hot_plate(self):
        """
        Initialise and connect to the HP60, and create a handler for the wrapper so we can use wrapped functions.
        """
        if "hot_plate" not in self.controllers:
            CentralController.init_hot_plate(self)
        self.hot_plate = SpraycoaterHotPlateWrapper(self.controllers["hot_plate"])

    def test_array(self) -> None:
        """
        1. Move to p0 + offset
        2. Move to p1 + offset
        """
        p0 = Point({"x": 50, "y": -50, "z": -75, "z1": -100, "z2": -100}, units="mm")
        p1 = Point({"x": 100, "y": -100, "z": -75, "z1": -100, "z2": -100}, units="mm")
        iter_offset = Point({"x": 10, "y": -10}, units="mm")

        # self.nozzle.move_by(Point({"x": 400, "y": -200, "z": -60, "z1": -75, "z2": -75}, units="mm"), safe=True)

        self.nozzle.move_to(point=p0, safe=True)

        for i in range(3):
            p0_offset = p0 + i*iter_offset
            p1_offset = p1 + i*iter_offset
            self.nozzle.move_to(point=p0_offset, safe=False, wait_until_idle=True)
            self.nozzle.extend()
            self.nozzle.move_to(point=p1_offset, safe=False, wait_until_idle=True)
            self.nozzle.retract()

        self.nozzle.move_to(Point(), safe=True)
