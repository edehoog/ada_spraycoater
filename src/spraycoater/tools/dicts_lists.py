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
# just a regular reverse dictionary...nothing to see here...
arduino_pin_to_relay_id = {v: k for k, v in arduino_relay_ports_map.items()}

arduino_digital_device_to_id = {"nozzle_solenoid": 1,
                                "air_solenoid": 0,
                                "generator_trigger": 2,
                                "air_blade_solenoid": 3,
                                "vial_transfer_rail_solenoid": 4 }
arduino_state_map = {"High": "1", "Low": "0"}
arduino_digital_device_to_pin = { "nozzle_solenoid" : 23,
                                  "air_solenoid": 22,
                                  "generator_trigger": 24,
                                  "air_blade_solenoid": 25,
                                  "vial_transfer_rail_solenoid": 26,
                                  "ultrasonic_bath": 30,
                                  # "light_curtain": 31,
                                  "generator_error": 53,
                                  "vial_transfer_rail": 27,
                                  "vial_transfer_sensor_inside": 31}
arduino_pwm_id_to_pin = { 0: 2, 1: 3, 2: 4, 3: 9 }
arduino_analog_device_to_pin = { "air_mfc": 2,
                                 "shroud_prop_valve": 3,
                                 "generator_control": 4,
                                 "hot_plate": 9}
arduino_analog_device_to_id = { "air_mfc": 0,
                                 "shroud_prop_valve": 1,
                                 "generator_control": 2,
                                 "hot_plate": 3 }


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
length_conversion_map = {"nm" : 1E-9, #conversion map centered around m
                     "um" : 1E-6,
                     "mm" : 1E-3,
                     "cm" : 1E-2,
                     "m" : 1,
                     "in (sacrilegious)" : 2.54E-2,
                     }
zaber_ang_velocity_units = { "deg" : Units.ANGULAR_VELOCITY_DEGREES_PER_SECOND,
                             "rad" : Units.ANGULAR_VELOCITY_RADIANS_PER_SECOND
                           }
zaber_ang_position_units = {"deg" : Units.ANGLE_DEGREES,
                            "rad" : Units.ANGLE_RADIANS
                           }

cavro_units = ["mL", "uL", "counts", "%"]
cavro_ports = { "solvent": 3,
                "waste": 1,
                "nozzle": 2 }
# cavro_port_code = { "i": 1,
#                     "e": 2,
#                     "o": 3 }
cavro_port_code = { "i": 1,
                    "o": 6 }
