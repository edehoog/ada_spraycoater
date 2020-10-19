import time
from .spraycoater_motion_wrapper import SpraycoaterMotionWrapper
from .spraycoater_arduino_wrapper import SpraycoaterArduinoWrapper
from .spraycoater_nozzle_wrapper import SpraycoaterNozzleWrapper
from .spraycoater_hot_plate_wrapper import SpraycoaterHotPlateWrapper
from .point import Point
from central_controller import CentralController
from .dicts_lists import spraycoater_maps


class SpraycoaterController(CentralController):
    """
    Controller for the Spraycoater. Don't worry about multi-threading, just make use of the is_busy signals to
    coordinate movements and actions.
    """
    def __init__(self):
        self.nozzle = None
        self.hot_plate = None

        self.init_nozzle()
        # self.init_hot_plate()
        # self.init_nidaq()
        self.init_arduino()
        self.init_cavro()
        # self.init_peristaltic()
        # self.init_motors() #This should go last, because this is when things move and might crash.

    def __del__(self):
        print("Cleaning up spraycoater.")
        if self.nozzle:
            self.nozzle.retract()
            self.nozzle.home(wait_until_idle=True)
        if self.hot_plate:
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

    def test_tecan(self):
        cavro = self.controllers["cavro"]
        cavro.home(0)

        s = cavro.cavro_list[0]
        print("Hi")
        cavro.cavro_list[0].move_absolute_counts(cavro.get_in_counts(s, 100, "%"), velocity_counts=cavro.get_in_counts(0, 20, "%"), wait=True)
        cavro.cavro_list[0].move_absolute_counts(cavro.get_in_counts(s, 0, "%"), velocity_counts=cavro.get_in_counts(0, 50, "%"), wait=True)
        print("Hi")
        for i in range(5):
            cavro.cavro_list[0].move_absolute_counts(cavro.get_in_counts(s, (i+1)*10, "%"), velocity_counts=cavro.get_in_counts(0, (i+1)*10, "%"), wait=True)
            cavro.cavro_list[0].move_absolute_counts(cavro.get_in_counts(s, 0, "%"), velocity_counts=cavro.get_in_counts(0, (i+1)*10, "%"), wait=True)

    def test_array(self) -> None:
        """
        1. Move to p0 + offset
        2. Move to p1 + offset
        """

        # p0 = Point({"x": 50, "y": -50, "z": -75, "z1": -100, "z2": -100}, units="mm")
        # p1 = Point({"x": 100, "y": -100, "z": -75, "z1": -100, "z2": -100}, units="mm")
        cavro = self.controllers["cavro"]

        for slide_loc in spraycoater_maps["slide_locations"]:
            p0 = slide_loc
            line_travel = Point({"x": 5}, units="cm")
            iter_offset = Point({"y": 2}, units="cm")

            # self.nozzle.move_by(Point({"x": 400, "y": -200, "z": -60, "z1": -75, "z2": -75}, units="mm"), safe=True)
            # print(p0)
            self.nozzle.move_to(point=p0, safe=True)

            self.nozzle.extend()
            for i in range(5):
                direction = (-1)**i
                # p0_offset = p0 + i*iter_offset
                if i > 0:
                    self.nozzle.move_by(point=iter_offset, safe=False, wait_until_idle=True)
                self.nozzle.move_by(point=direction*line_travel, safe=False, wait_until_idle=False)
                cavro.cavro_list[0].move_abs_counts(cavro.get_in_counts(100, "%"), velocity_counts=cavro.get_in_counts(10, "%"))
                self.nozzle.wait_until_idle()
                cavro.cavro_list[0].move_abs_counts(cavro.get_in_counts(0, "%"), velocity_counts=cavro.get_in_counts(50, "%"), wait=True)


            self.nozzle.retract()

        self.nozzle.move_to(Point(), safe=True)
