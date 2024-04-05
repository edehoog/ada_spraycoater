import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point

try:
    from src.spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params
except ModuleNotFoundError as e:
    from spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params


def spray_script(SCController):
    # nep = get_non_experimental_params()
    # ep = get_experimental_params()
    nep = {'sample_draw_location': {'x': 439, 'y': -256, 'z': -71.5, 'units': 'mm'},
           # 'sample_draw_location': {'x': 438.25, 'y': -252.5, 'z': -84.2, 'units': 'mm'},
           'sample_draw_wait': 2,
           'slide_location_index': 1,
           'starting_point_offset': {'x': 0, 'y': 0, 'z': 0, 'units': 'mm'},
           'spray_generator_power': 50,  # 50 = 3 watts
           'rinse_volume': 0.5,
           'num_rinses': 2,
           'solvent_load_volume': 0,
           'rinse_generator_power': 50,
           'rinse_flow_rate': 0.2,
           'air_gap': 0.05,
           'pierce_method': 'motor',
           'min_temperature': 25,
           'use_hot_plate': False,
           'use_air_blade': True,
           'path_type': 'raster',
           'stream_video': False,
           'record_video': False,
           'move_up_during_pause': True,
           'press_enter_to_transfer': True
           }

    ep = {'sample_draw_volume': 0.320,
          'spray_volume': 0.300,
          'spray_flow_rate': 0.002,  # ml/s
          'spray_height': 15,
          'spray_length': {'x': 0, 'y': -50, 'units': 'mm'},
          'spray_width': {'x': 25, 'y': 0, 'units': 'mm'},
          'num_lines': 12,
          'num_passes': 3,
          'combustion_time': 10,  # aka pause time
          'combustion_temp': 250,
          'air_flow_rate': 73,  # as a % of max throughput
          }

    SCController.initialize_parameters(**nep)
    SCController.transfer_vial(to_external_station=True)
    SCController.perform_spraycoat(parameters=ep)

    # SCController.perform_spraycoat()
