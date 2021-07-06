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

    exp_params["spray_volume"] = 0.3
    exp_params["sample_draw_volume"] = 0.31
    exp_params["spray_flow_rate"] = 0.003
    exp_params["combustion_temp"] = 225
    exp_params["combustion_time"] = 30
    exp_params["spray_height"] = 15  # in mm
    exp_params["num_lines"] = 12
    exp_params["num_passes"] = 10
    exp_params["spray_length"] = NozzlePoint({'x': 0, 'y': -50}, units='mm')
    exp_params["spray_width"] = NozzlePoint({'x': 24, 'y': 0}, units='mm')


    water_beaker = NozzlePoint({ "x": 86.60,
                                "y": -122.5,
                                "z": -(75 + 27.5)}, units="mm")  # z+z1

    # the vial will be uncapped and the nozzle must extend below the metal piece with the holes in it
    vial_no_toppiece = NozzlePoint({ "x": 438.25,
                                 "y": -252.5,
                                 "z": -84.2}, units="mm")

    non_exp_params["path_type"] = 'raster'
    non_exp_params["move_up_during_pause"] = True
    non_exp_params["sample_draw_location"] = vial_no_toppiece
    non_exp_params["stream_video"] = False
    non_exp_params["record_video"] = False


    # Optionally offset the initial spray location, and adjust the spray height so that it is above the substrate.
    slide_loc = NozzlePoint({"x": 291.35,
                             "y": -187.14,
                             "z": -68.85,
                             "z1": 0,
                             "z2": 0}, units="mm")




    SCController._parent.initialize_parameters(**non_exp_params)
    SCController.motors.home_all_axes()


    SCController.perform_spraycoat(parameters=exp_params)


