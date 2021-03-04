import time
from src.spraycoater.spraycoater_controller.dicts_lists import spraycoater_maps
from src.spraycoater.spraycoater_controller.point import Point
try:
    from src.spraycoater.tools.create_generic_sample import get_generic_sample, get_non_experimental_params, get_experimental_params
except ModuleNotFoundError as e:
    from spraycoater.tools.create_generic_sample import get_generic_sample, get_non_experimental_params, get_experimental_params

def spray_script(SCController):
    exp_params = get_experimental_params()
    non_exp_params = get_non_experimental_params()

    hotplate_temp = 60
    exp_params["spray_volume"] = 500 / 1000 # mL
    exp_params["num_lines"] = 15
    exp_params["num_passes"] = 3
    exp_params["combustion_time"] = 1  # s
    exp_params["sample_draw_volume"] = 0.55
    exp_params["spray_flow_rate"] = 0.005 # ml/s
    exp_params["spray_height"] = {
        "z": 15,
        "units": "mm"}
    exp_params["spray_path"] = {  # the length of the pattern in mm this is likely fixed
       "x": 0,
       "y": -30,
       "units": "mm"}
    exp_params["total_increment"] = {
        "x": 25,
        "y": 0,
        "units": "mm"}

    print(exp_params)

    non_exp_params["rinse_volume"] = 1  # mL
    non_exp_params["num_rinses"] = 2
    non_exp_params["rinse_flow_rate"] = 0.3  # mL /s

    non_exp_params["sample_draw_location"] = spraycoater_maps["manual_vials"][0]
    non_exp_params["pierce_method"] = "air"
    non_exp_params["starting_point_offset"] = {  # Use this to add an offset to slide_loc.
        "x": 0,
        "y": -13,
        "z": 0,
        "units": "mm"}

    print(non_exp_params)
    SCController.hot_plate.set_temp(hotplate_temp)
    time.sleep(5) #time to give nidaq to start recording.
    for i in range(50):
        print(SCController.hot_plate.surface_temperature) # to see surface temperature (TC1)


    SCController.initialize_parameters(**non_exp_params)
    SCController.perform_spraycoat(parameters=exp_params)
