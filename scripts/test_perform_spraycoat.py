import time
from src.spraycoater.spraycoater_controller.dicts_lists import spraycoater_maps
from src.spraycoater.spraycoater_controller.point import Point


def spray_script(SCController):
    SCController.perform_spraycoat()
    # motors = SCController._controllers["motors"]
    # motors.home_all_axes()
    #
    # vial_platform = spraycoater_maps["vial_platform"]
    # SCController.nozzle.move_to(point=vial_platform, safe=True, wait_until_idle=True)
