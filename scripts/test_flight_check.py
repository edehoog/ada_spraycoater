import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint
try:
    from src.spraycoater.tools.create_generic_sample import get_generic_sample, get_non_experimental_params, get_experimental_params
except ModuleNotFoundError as e:
    from spraycoater.tools.create_generic_sample import get_generic_sample, get_non_experimental_params, get_experimental_params

def spray_script(SCController):
    exp_params = {'sample_draw_volume': 0.42,
                  'spray_volume': 0.4,
                  'spray_flow_rate': 0.005,
                  'spray_height': {'z': 15.0, 'units': 'mm'},
                  'spray_length': {'x': 0, 'y': -30, 'units': 'mm'},
                  'spray_width': {'x': 18, 'y': 0, 'units': 'mm'},
                  'num_lines': 15,
                  'num_passes': 3,
                  'combustion_time': 0,
                  'combustion_temp': 100}
                  # 'combustion_temp': 220.0}

    non_exp_params = {'sample_draw_location': {'x': 438.25, 'y': -256.4, 'z': -72.45, 'units': 'mm'},
                      'sample_draw_wait': 2,
                      'slide_location_index': 1,
                      'starting_point_offset': {'x': 3, 'y': -22.5, 'z': 0, 'units': 'mm'},
                      'spray_generator_power': 50,
                      'rinse_volume': 0.5,
                      'num_rinses': 1,
                      'solvent_load_volume': 0.2,
                      'rinse_generator_power': 50,
                      'rinse_flow_rate': 0.3,
                      'air_gap': 0.05,
                      'pierce_method': 'motor',
                      'min_temperature': 25,
                      'use_hot_plate': False,
                      'use_air_blade': True}

    SCController.initialize_parameters(**non_exp_params)
    SCController.perform_spraycoat(parameters=exp_params)
