try:
    from src.spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params
except ModuleNotFoundError as e:
    from spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params


def spray_script(SCController):
    num_vials = 13
    num_passes_per_vial = 1
    spray_volume = 1.923  # max 2.0 mL
    params = {'sample_draw_volume': spray_volume + 0.05,  # 0.05 greater than number below
              'spray_volume': spray_volume,

              'combustion_temp': 90,  # hotplate
              'air_flow_rate': 75,  # %
              'combustion_time': 0,  # aka pause time
              'spray_height': 5,  # mm
              'spray_flow_rate': 0.02,  # ml/s
              'num_passes': 1,
              'spray_length': {'x': 0, 'y': -105, 'units': 'mm'},
              'spray_width': {'x': 55, 'y': 0, 'units': 'mm'},
              'num_lines': 25,
              }

    # non-experimental parameters
    non_exp_params = {'pattern_start_point': {'x': 68.5, 'y': -105, 'z': -65.2, 'units': 'mm'},
                      # NOTE: DRAWING FROM HPLC VIAL, NOT  20mL VIAL
                      'sample_draw_location': {'x': 474.5, 'y': -81.5, 'z': -18.4, 'units': 'mm'},  # vial transfer rail
                      # 'sample_draw_location': {'x': 51.5, 'y': -101, 'z': -38, 'units': 'mm'}, # sonic bath center - small vial
                      # 'sample_draw_location': {'x': 81, 'y': -117, 'z': -47, 'units': 'mm'}, # sonic bath center - large vial
                      'starting_point_offset': {'x': 0, 'y': 0, 'z': 0, 'units': 'mm'},
                      'sonic_bath_time': 0,
                      'num_pipette_mixes': 0,  #
                      'pipette_mix_amount': 0,  # mL
                      'wait_after_spraycoat': 0,
                      'sample_draw_wait': 3,
                      'slide_location_index': 1,
                      'spray_generator_power': 50,  # 50 = 3 watts
                      'rinse_volume': 2.5,
                      'num_rinses': 1,
                      'solvent_load_volume': 0.3,
                      'rinse_generator_power': 50,
                      'rinse_flow_rate': 0.2,
                      'air_gap': 0.06,
                      'pierce_method': 'air',
                      'min_temperature': 25,
                      'use_hot_plate': False,
                      'use_air_blade': True,
                      'path_type': 'raster',
                      'stream_video': False,
                      'record_video': False,
                      'move_up_during_pause': False,
                      'press_enter_to_draw': False,
                      'press_enter_to_transfer': True,
                      }

    SCController.initialize_parameters(**non_exp_params)

    for iterations in range(num_vials):
        SCController.prepare_spraycoat(parameters=params)
        if SCController.transfer_vial(to_external_station=False, delay=10, press_enter_to_transfer=True):
            for passes in range(num_passes_per_vial):
                print(f"Running pass {passes + 1}")
                if passes > 0:
                    SCController.prepare_spraycoat(parameters=params)
                SCController.perform_spraycoat(parameters=params)
        SCController.transfer_vial(to_external_station=True, press_enter_to_transfer=False)
