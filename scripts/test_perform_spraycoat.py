import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point
try:
    from src.spraycoater.tools.create_generic_sample import get_generic_sample
except ModuleNotFoundError as e:
    from spraycoater.tools.create_generic_sample import get_generic_sample

def spray_script(SCController):
    SCController.perform_spraycoat()
