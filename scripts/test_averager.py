import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point
try:
    from src.spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params
except ModuleNotFoundError as e:
    from spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params

def spray_script(SCController):

    exp_params = get_experimental_params()
    non_exp_params = get_non_experimental_params()

    exp_params["num_passes"] = 5

    SCController._parent.initialize_parameters(**non_exp_params)
    SCController.motors.home_all_axes()


    SCController.perform_spraycoat(parameters=exp_params)

    SCController.perform_spraycoat(parameters=exp_params)

    SCController.perform_spraycoat(parameters=exp_params)
