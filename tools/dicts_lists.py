from zaber_motion import Units
from zaber_motion.ascii import AxisType

"""
Dict and list definitions that are used in more than one module.
"""

#NIDAQ Plot colours
# Generally accepted "visually distinct" colour set
kelly_colours = ['222222', 'F3C300', '875692', 'F38400', \
                'A1CAF1', 'BE0032', 'C2B280', '848482', '008856', \
                'E68FAC', '0067A5', 'F99379', '604E97', 'F6A600', \
                'B3446C', 'DCD300', '882D17', '8DB600', '654522', \
                'E25822', '2B3D26']

#Arduino
arduino_relay_ports = [i for i in range(22, 31)]
arduino_relay_ports_map = {}
for i, port in enumerate(arduino_relay_ports):
    arduino_relay_ports_map[i] = port
arduino_state_map = {"High": "1", "Low": "0"}

#Reglo ICC peristaltic pump
reglo_icc_mode_map = {"RPM" : "L",
                 "Flow rate": "M",
                 "Volume (fixed rate)": "O",
                 "Volume (fixed time)": "G",
                 "Volume with pause": "Q",
                 "Time": "N",
                 "Time with pause": "P"}
reglo_icc_direction_bool_map = {"Clockwise": True, "Counter-clockwise": False}
reglo_icc_volume_units = ["uL", "mL", "L"]
reglo_icc_volume_to_ml_conversion_map= {"uL": 0.001,
                                        "mL": 1,
                                        "L": 1000
                                        }
reglo_icc_flow_rate_units = ["rpm", "uL/min", "mL/min", "L/min"]
reglo_icc_time_units = ["seconds", "minutes", "hours"]
reglo_icc_time_to_seconds_conversion_map = {"seconds": 1,
                                            "minutes": 60,
                                            "hours": 3600
                                            }

#Hot plate
hot_plate_temp_units = ["Celcius", "Fahrenheit"]

#Zaber
zaber_velocity_units = {"nm" : Units.VELOCITY_NANOMETRES_PER_SECOND,
                     "um" : Units.VELOCITY_MICROMETRES_PER_SECOND,
                     "mm" : Units.VELOCITY_MILLIMETRES_PER_SECOND,
                     "cm" : Units.VELOCITY_CENTIMETRES_PER_SECOND,
                     "m" : Units.VELOCITY_METRES_PER_SECOND,
                     "in (sacrilegious)" : Units.VELOCITY_INCHES_PER_SECOND,
                     "native" : Units.NATIVE
                     }
zaber_length_units = {"nm" : Units.LENGTH_NANOMETRES,
                     "um" : Units.LENGTH_MICROMETRES,
                     "mm" : Units.LENGTH_MILLIMETRES,
                     "cm" : Units.LENGTH_CENTIMETRES,
                     "m" : Units.LENGTH_METRES,
                     "in (sacrilegious)" : Units.LENGTH_INCHES,
                     "native" : Units.NATIVE
                     }
zaber_ang_velocity_units = { "deg" : Units.ANGULAR_VELOCITY_DEGREES_PER_SECOND,
                             "rad" : Units.ANGULAR_VELOCITY_RADIANS_PER_SECOND
                           }
zaber_ang_position_units = {"deg" : Units.ANGLE_DEGREES,
                            "rad" : Units.ANGLE_RADIANS
                           }

# spraycoater_maps = {
#                         "axis_order" : {
#                                 "z1" : 0,
#                                 "z2" : 1,
#                                 "x" : 2,
#                                 "z" : 3,
#                                 "y" : 4
#                         },
#                         "min_limits_mm": {
#                             "z1": 0,
#                             "z2": 0,
#                             "x": 0,
#                             "z": 0,
#                             "y": 0
#                         },
#                         "max_limits_mm" : {
#                                 "z1" : 101,
#                                 "z2" : 101,
#                                 "x" : 555,
#                                 "z" : 75,
#                                 "y" : 320
#                         },
#                         "coord_direction" : {
#                             "z1": -1,
#                             "z2": -1,
#                             "x": 1,
#                             "z": -1,
#                             "y": -1
#                         },
#                         "v_axes" : { # dictionary for quick search on which axes are vertical.
#                             "z": None,
#                             "z1": None,
#                             "z2": None
#                         },
#                         "safe_height_mm": { # safe height in mm.
#                             "z1": -10,
#                             "z2": -10,
#                             "z": -10
#                         },
#                         "min_step_mm": {
#                             "z1": 0.012192, #LSM100B-E03T4
#                             "z2": 0.012192, #LSM100B-E03T4
#                             "x": 0.127, #X-LRQ600DP-E01C
#                             "z": 0.127, #X-LRQ075DP-E01C
#                             "y": 0.127  #X-LRQ450DP-E01C
#                         },
#                         # "slide_locations": [
#                         #     Point()
#                         # ]
#                         #
#     }
