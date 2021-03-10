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

    exp_params["spray_volume"] = 0.100
    exp_params["spray_flow_rate"] = 0.005
    exp_params["combustion_temp"] = 220
    exp_params["combustion_time"] = 5
    exp_params["spray_height"] = {'z': 5, 'units': 'mm'}
    exp_params["num_lines"] = 0
    exp_params["num_passes"] = 1
    exp_params["spray_length"] = {'x': 0, 'y': -40, 'units': 'mm'}
    exp_params["spray_width"] = {'x': 18, 'y': 0, 'units': 'mm'}
    exp_params["sample_draw_volume"] = 0.11
    print(exp_params)

    non_exp_params["sample_draw_location"] = spraycoater_maps["manual_vials"][0]
    # non_exp_params["sample_draw_location"] = spraycoater_maps["vial_platform"]
    non_exp_params["starting_point_offset"] = {'x': 12.5, 'y': -30, 'z': 0, 'units': 'mm'}
    # non_exp_params["pierce_method"] = "air"
    print(non_exp_params)
    SCController.hot_plate.set_temp(0)
    # time.sleep(5) #time to give nidaq to start recording.
    # for i in range(50):
    #     print(SCController.hot_plate.surface_temperature) # to see surface temperature (TC1)


    SCController.initialize_parameters(**non_exp_params)
    SCController.perform_spraycoat(parameters=exp_params)
    # sample["spray_volume"] = 10
    # for vial in spraycoater_maps["manual_vials"]:
    #     print(vial)
    # print(spraycoater_maps["manual_vials"])

    # SCController.perform_spraycoat(parameters=sample)
    # motors = SCController._controllers["motors"]
    # motors.home_all_axes()
    #
    # vial_platform = spraycoater_maps["vial_platform"]
    # SCController.nozzle.move_to(point=vial_platform, safe=True, wait_until_idle=True)
