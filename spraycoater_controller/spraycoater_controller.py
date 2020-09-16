import time
from .spraycoater_motion_wrapper import SpraycoaterMotionWrapper
from .spraycoater_arduino_wrapper import SpraycoaterArduinoWrapper
from .spraycoater_nozzle_wrapper import SpraycoaterNozzleWrapper
from .spraycoater_hot_plate_wrapper import SpraycoaterHotPlateWrapper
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
        # self.init_arduino()
        # self.init_peristaltic()
        # self.init_motors() #This should go last, because this is when things move and might crash.

    def __del__(self):
        print("Cleaning up spraycoater.")
        self.nozzle.retract()
        self.nozzle.home()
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

    # def test_sequence(self) -> None:
    #     # self.move_by(["x"], [600], ["mm"]) # Should fail
    #     self.home(wait_until_idle=True)
    #     self.move_by(["x"], [555], ["mm"])  # Should succeed
    #     self.stop(["x"])  # Immediately stop to make sure the motors respond to stop commands.
    #     self.move_by(["z", "y", "z2"], [-5, -5, -10], ["cm", "cm", "mm"], wait_until_idle=True)
    #     self.move_to(["z1"], [-5], ["cm"])
    #     self.controllers["peristaltic"].set_channel_mode(1, "RPM")
    #     self.controllers["peristaltic"].set_channel_rpm(1, 50)
    #     self.controllers["peristaltic"].start(1)
    #     self.nozzle.extend()
    #     while self.is_busy_motors(["z1"]):
    #         print(self.controllers["motors"].get_positions()[0])
    #     self.controllers["peristaltic"].stop(1)
    #     time.sleep(1)
    #     self.nozzle.retract()
    #     # self.controllers["peristaltic"].set_channel_mode(1, "Volume (fixed rate)")
    #     # self.controllers["peristaltic"].set_channel_volume(1, 5, "uL")
    #     # self.controllers["peristaltic"].start(1)
    #     self.move_to(["z1"], [-2.5], ["cm"])
    #     # while self.controllers["peristaltic"].is_busy_any():
    #     #     print("Dispensing...")
    #     # self.controllers["peristaltic"].stop(1)
    #     self.nozzle.extend()
    #     time.sleep(0.5)
    #     self.home(wait_until_idle=True)
    #     print("Finished sequence.")

    def test_array(self) -> None:
        """
        1. Move to p0 + offset
        2. Move to p1 + offset
        """
        p0 = {"x": 50, "y": -50, "z": -50, "z1": -50, "z2": -50}
        p1 = {"x": 0, "y": 0, "z": -50, "z1": -50, "z2": -50}
        iter_offset = {"x": 10, "y": -10, "z": 0, "z1": 0, "z2": 0}
        # self.nozzle.move_to(locs=[50]*6, units=["mm"]*6, wait_until_idle=True)

        for i in range(5):
            p0_offset = {k:p0[k]+iter_offset[k]*i for k in p0}
            p1_offset = {k:p1[k]+iter_offset[k]*i for k in p1}
            print(p0_offset.keys())
            print(p0_offset.values())
            self.nozzle.move_to(axes=p0_offset.keys(), locs=p0_offset.values(), units=["mm"]*6, wait_until_idle=True)
            self.nozzle.extend()
            self.nozzle.move_to(axes=p1_offset.keys(), locs=p1_offset.values(), units=["mm"]*6, wait_until_idle=True)
            self.nozzle.retract()


