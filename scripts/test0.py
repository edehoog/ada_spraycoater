from spraycoater_controller.dicts_lists import spraycoater_maps
from spraycoater_controller.point import *
import time

def spray_script(SCController):
    cavro = SCController._controllers["cavro"]

    cavro.home(0)
    cavro.load_solvent(0, 0.5, "mL", return_after=True)
    # rinse 0.5 mL
    SCController.mist(0.5, "mL", speed=0.2, return_after=False, wait=True)


