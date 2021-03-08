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

# generic_sample = {"spray_volume": 0.1, # mL
#           "spray_flow_rate": 0.01, # mL/s
#           "spray_path": spray_path,
#           "spray_height": spray_height, # TODO change to float
#           "total_increment": total_increment,
#           "num_lines": 3,
#           "num_passes": 3,
#           "combustion_time": 1, # seconds
#           "sample_draw_volume": 0.27, # mL
#           "sample_draw_location": sample_draw_location,
#           "sample_draw_wait": 2, #s
#           "slide_location_index": 0, # the slide index for which slide to spray on. [0, 1] <-> [L, R]
#           "starting_point_offset" : starting_point_offset, # Use this to add an offset to slide_loc.
#           "spray_generator_power" : 50, # %
#           "rinse_volume": 0.5, # mL
#           "num_rinses": 1,
#           "solvent_load_volume": 0, # mL
#           "rinse_generator_power" : 50, # %
#           "rinse_flow_rate" : 0.3, # mL/s
#           "air_gap": 0.05 # mL
#           }

# "x": 438.25,
# "y": -256.40,
# "z": -75.45,
# "z1": 0,
# "z2": 0}, units="mm")
#
# "sample_draw_location": {
#     "x": 438.25,
#     "y": -256.40,
#     "z": -72.45,
#     "units": "mm"
#

non_experimental_params = {
    # "sample_draw_location": {
    #     "x": 437,
    #     "y": -250.9,
    #     "z": -69,
    #     "units": "mm"
    # },
    "sample_draw_location": {
        "x": 438.25,
        "y": -256.40,
        "z": -72.45,
        "units": "mm"
    },
    "sample_draw_wait": 2,  # s
    "slide_location_index": 1,  # the slide index for which slide to spray on. [0, 1] <-> [L, R]
    "starting_point_offset": {  # Use this to add an offset to slide_loc.
        "x": 0,
        "y": 0,
        "z": 0,
        "units": "mm"
    },
    "spray_generator_power": 50,  # %
    "rinse_volume": 0.5,  # mL
    "num_rinses": 1,
    "solvent_load_volume": 0.2,  # mL
    "rinse_generator_power": 50,  # %
    "rinse_flow_rate": 0.1,  # mL /s
    "air_gap": 0.05,  # mL
    "pierce_method": "motor",
    "use_hot_plate": False,
    "use_air_blade": True,
    "min_temperature": 20
}

experimental_params = {
    "spray_volume": 0.1,  # mL
    "spray_flow_rate": 0.05,  # mL
    "spray_height": {
        "z": 10,
        "units": "mm"
    },
    "spray_length": {  # the length of the pattern in mm this is likely fixed
        "x": 0,
        "y": -50,
        "units": "mm"
    },
    "spray_width": {
        "x": 24,
        "y": 0,
        "units": "mm"
    },
    "num_lines": 3,
    "num_passes": 3,
    "combustion_time": 1,  # s
    "combustion_temp": 25, # deg C
    "sample_draw_volume": 0.25
}

def get_generic_sample():
    return copy.deepcopy(generic_sample)

def get_non_experimental_params():
    return copy.deepcopy(non_experimental_params)

def get_experimental_params():
    return copy.deepcopy(experimental_params)

if __name__ == "__main__":
    exp_params = get_experimental_params()
    non_exp_params = get_non_experimental_params()
    print(exp_params)
    print(non_exp_params)