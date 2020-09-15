import time
from .spraycoater_motion_wrapper import SpraycoaterMotionWrapper
from .spraycoater_arduino_wrapper import SpraycoaterArduinoWrapper
from .spraycoater_hot_plate_wrapper import SpraycoaterHotPlateWrapper
from central_controller import CentralController
from tools.dicts_lists import zaber_length_units, spraycoater_maps


class SpraycoaterController(CentralController,
                            SpraycoaterMotionWrapper,
                            SpraycoaterArduinoWrapper,
                            SpraycoaterHotPlateWrapper):
    """
    Controller for the Spraycoater. Don't worry about multi-threading, just make use of the is_busy signals to
    coordinate movements and actions.
    """

    def __init__(self):
        # CentralController.__init__(self)
        # self.init_hot_plate()
        # self.init_nidaq()
        self.init_arduino()
        # self.init_peristaltic()
        # self.init_motors() #This should go last, because this is when things move and might crash.

    def __del__(self):
        print("Cleaning up spraycoater.")
        if "hot_plate" in self.controllers:
            SpraycoaterHotPlateWrapper.__del__(self)
        if "arduino" in self.controllers:
            SpraycoaterArduinoWrapper.__del__(self)
        if "motors" in self.controllers:
            SpraycoaterMotionWrapper.__del__(self)

    def init_motors(self):
        CentralController.init_motors(self)
        SpraycoaterMotionWrapper.init_motors(self)

    def init_arduino(self) -> None:
        CentralController.init_arduino(self)
        SpraycoaterArduinoWrapper.init_arduino(self)

    def test_sequence(self) -> None:
        # self.move_by(["x"], [600], ["mm"]) # Should fail
        self.home(wait_until_idle=True)
        self.move_by(["x"], [555], ["mm"])  # Should succeed
        self.stop(["x"])  # Immediately stop to make sure the motors respond to stop commands.
        self.move_by(["z", "y", "z2"], [-5, -5, -10], ["cm", "cm", "mm"], wait_until_idle=True)
        self.move_to(["z1"], [-5], ["cm"])
        self.controllers["peristaltic"].set_channel_mode(1, "RPM")
        self.controllers["peristaltic"].set_channel_rpm(1, 50)
        self.controllers["peristaltic"].start(1)
        self.extend_nozzle()
        while self.is_busy_motors(["z1"]):
            print(self.controllers["motors"].get_positions()[0])
        self.controllers["peristaltic"].stop(1)
        time.sleep(1)
        self.retract_nozzle()
        # self.controllers["peristaltic"].set_channel_mode(1, "Volume (fixed rate)")
        # self.controllers["peristaltic"].set_channel_volume(1, 5, "uL")
        # self.controllers["peristaltic"].start(1)
        self.move_to(["z1"], [-2.5], ["cm"])
        # while self.controllers["peristaltic"].is_busy_any():
        #     print("Dispensing...")
        # self.controllers["peristaltic"].stop(1)
        self.extend_nozzle()
        time.sleep(0.5)
        self.home(wait_until_idle=True)
        print("Finished sequence.")
