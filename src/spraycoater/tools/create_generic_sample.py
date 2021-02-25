import copy

spray_path = {  # the length of the pattern in mm
    "x": 0,
    "y": -50,
    "z": 0,
    "z1": 0,
    "z2": 0,
    "units": "mm"}
total_increment = {  # the length of the pattern in mm
    "x": 24,
    "y": 0,
    "z": 0,
    "z1": 0,
    "z2": 0,
    "units": "mm"}
starting_point_offset = {  # the length of the pattern in mm
    "x": 0,
    "y": 0,
    "z": 0,
    "z1": 0,
    "z2": 0,
    "units": "mm"}

spray_height = {  # the length of the pattern in mm
    "x": 0,
    "y": 0,
    "z": 10,
    "z1": 0,
    "z2": 0,
    "units": "mm"}

sample_draw_location = { # vial hand-off location.
    "x": 437,
    "y": -250.9,
    "z": -69,
    "z1": 0,
    "z2": 0,
    "units": "mm"}

generic_sample = {"spray_volume": 0.1, # mL
          "spray_flow_rate": 0.01, # mL/s
          "spray_path": spray_path,
          "spray_height": spray_height, # TODO change to float
          "total_increment": total_increment,
          "num_lines": 3,
          "num_passes": 3,
          "combustion_time": 1, # seconds
          "sample_draw_volume": 0.27, # mL
          "sample_draw_location": sample_draw_location,
          "sample_draw_wait": 2, #s
          "slide_location_index": 0, # the slide index for which slide to spray on. [0, 1] <-> [L, R]
          "starting_point_offset" : starting_point_offset, # Use this to add an offset to slide_loc.
          "spray_generator_power" : 50, # %
          "rinse_volume": 0.5, # mL
          "num_rinses": 1,
          "solvent_load_volume": 0, # mL
          "rinse_generator_power" : 50, # %
          "rinse_flow_rate" : 0.3, # mL/s
          "air_gap": 0.05 # mL
          }

def get_generic_sample():
    return copy.deepcopy(generic_sample)


