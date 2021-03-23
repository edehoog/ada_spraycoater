import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint
try:
    from src.spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params
except ModuleNotFoundError as e:
    from spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params

def spray_script(SCController):
    exp_params = get_experimental_params()
    non_exp_params = get_non_experimental_params()

    exp_params["spray_volume"] = 0.1
    exp_params["spray_flow_rate"] = 0.005
    exp_params["combustion_temp"] = 25
    exp_params["combustion_time"] = 1
    # exp_params["spray_height"] = {'z': 15, 'units': 'mm'}
    exp_params["spray_height"] = 15 # in mm
    exp_params["num_lines"] = 0
    exp_params["num_passes"] = 1
    exp_params["spray_length"] = {'x': 0, 'y': -40, 'units': 'mm'}
    exp_params["spray_width"] = {'x': 18, 'y': 0, 'units': 'mm'}
    exp_params["sample_draw_volume"] = 0.11
    print(exp_params)
    manual_vial = NozzlePoint({ "x": 15.00,
                                "y": -237.84,
                                "z": -135.09}, units="mm")
    # non_exp_params["sample_draw_location"] = spraycoater_points["manual_vials"][0]
    # non_exp_params["sample_draw_location"] = manual_vial
    non_exp_params["sample_draw_location"] = spraycoater_points["vial_platform"]
    non_exp_params["starting_point_offset"] = {'x': 12.5, 'y': -30, 'z': 0, 'units': 'mm'}
    non_exp_params["stream_video"] = False
    non_exp_params["record_video"] = False
    # non_exp_params["pierce_method"] = "air"
    non_exp_params["starting_point_offset"] = {'x': 12.5, 'y': -30, 'z': 0, 'units': 'mm'}
    non_exp_params["path"] = 'circle'
    non_exp_params["circle_params"] = { 'center': [100, -100], # in mm
                                        'num_vertices': 100,
                                        'speed': 20, # in mm/s
                                        'radius': 50 # in mm
                                        }

    x_translate = 100
    y_translate = -100
    num_vertices = 100
    speed = 20
    r = 50 # in mm

    print(non_exp_params)
    SCController.hot_plate.set_temp(0)

    SCController._parent.initialize_parameters(**non_exp_params)
    SCController.perform_spraycoat(parameters=exp_params)
