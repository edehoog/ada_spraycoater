import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point
try:
    from src.spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params
except ModuleNotFoundError as e:
    from spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params

def spray_script(SCController):

    nep = get_non_experimental_params()
    ep = get_experimental_params()
    ep["combustion_temp"] = 50
    SCController.initialize_parameters(**nep)
    SCController.perform_spraycoat(parameters=ep)
    ep["combustion_temp"] = 75
    SCController.perform_spraycoat(parameters=ep)

    # SCController.perform_spraycoat()
