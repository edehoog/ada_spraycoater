import time
from .spraycoater_motion_wrapper import SpraycoaterMotionWrapper
from central_controller import CentralController


class SpraycoaterController(CentralController, SpraycoaterMotionWrapper):
    def __init__(self):
        CentralController.__init__(self)
        self.init_motors()
        self.init_hot_plate()
        self.init_nidaq()
        self.init_arduino()
        self.init_peristaltic()

    def test_sequence(self) -> None:
        self.move_by(["z", "y", "z2"], [5, 5, 10], ["cm", "cm", "mm"], wait_until_idle=True)
        self.controllers["motors"].move_absolute(0, 5, "cm", wait_until_idle=False)
        self.controllers["peristaltic"].set_channel_mode(1, "RPM")
        self.controllers["peristaltic"].set_channel_rpm(1, 50)
        self.controllers["peristaltic"].start(1)
        while(self.controllers["motors"].is_busy(0)):
            print(self.controllers["motors"].get_positions()[0])
        self.controllers["peristaltic"].stop(1)
        time.sleep(1)
        self.controllers["peristaltic"].set_channel_mode(1, "Volume (fixed rate)")
        self.controllers["peristaltic"].set_channel_volume(1, 5, "uL")
        self.controllers["peristaltic"].start(1)
        self.controllers["motors"].move_absolute(0, 2.5, "cm", wait_until_idle=False)
        while(self.controllers["peristaltic"].is_busy_any()):
            print("Dispensing...")
        self.controllers["peristaltic"].stop(1)
        time.sleep(1)
        # self.controllers["motors"].home_axis(id=0)
        self.controllers["motors"].home_all_axes()
        # time.sleep()
        print("Finished sequence.")
        return

