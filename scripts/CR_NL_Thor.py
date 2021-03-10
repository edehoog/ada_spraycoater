import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point
try:
    from src.spraycoater.tools.create_generic_sample import get_generic_sample, get_non_experimental_params, get_experimental_params
except ModuleNotFoundError as e:
    from spraycoater.tools.create_generic_sample import get_generic_sample, get_non_experimental_params, get_experimental_params

def spray_script(SCController):
    exp_params = get_experimental_params()
    non_exp_params = get_non_experimental_params()

    exp_params["combustion_temp"] = 60
    exp_params["spray_volume"] = 500 / 1000 # mL
    exp_params["num_lines"] = 15
    exp_params["num_passes"] = 3
    exp_params["combustion_time"] = 1  # s
    exp_params["sample_draw_volume"] = 0.55
    exp_params["spray_flow_rate"] = 0.005 # ml/s
    exp_params["spray_height"] = {
        "z": 12,
        "units": "mm"}
    exp_params["spray_length"] = {  # the length of the pattern in mm this is likely fixed
       "x": 0,
       "y": -30,
       "units": "mm"}
    exp_params["spray_width"] = {
        "x": 25,
        "y": 0,
        "units": "mm"}

    print(exp_params)

    non_exp_params["rinse_volume"] = 0.7  # mL
    non_exp_params["num_rinses"] = 1
    non_exp_params["rinse_flow_rate"] = 0.3  # mL /s

    non_exp_params["sample_draw_location"] = spraycoater_points["manual_vials"][0]
    non_exp_params["pierce_method"] = "air"
    non_exp_params["starting_point_offset"] = {  # Use this to add an offset to slide_loc.
        "x": 0,
        "y": -13,
        "z": 0,
        "units": "mm"}

    print(non_exp_params)

    SCController.initialize_parameters(**non_exp_params)
    SCController.perform_spraycoat(parameters=exp_params)
