#NIDAQ Plot colours
# Generally accepted "visually distinct" colour set
kelly_colours = ['222222', 'F3C300', '875692', 'F38400', \
                'A1CAF1', 'BE0032', 'C2B280', '848482', '008856', \
                'E68FAC', '0067A5', 'F99379', '604E97', 'F6A600', \
                'B3446C', 'DCD300', '882D17', '8DB600', '654522', \
                'E25822', '2B3D26']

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
