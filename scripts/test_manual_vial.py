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
    print(exp_params)
    print(non_exp_params)
    sample = get_generic_sample()
    print(sample["sample_draw_location"])
    sample["spray_volume"] = 0.2
    sample["spray_flow_rate"] = 0.05
    sample["sample_draw_location"] = spraycoater_maps["manual_vials"][0]
    print(sample["sample_draw_location"])
    SCController.perform_spraycoat(parameters=sample)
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
