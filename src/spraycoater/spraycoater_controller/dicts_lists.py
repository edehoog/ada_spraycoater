from .point import Point
import numpy as np

spraycoater_maps = {
                        "axis_order" : {
                                "z1" : 0,
                                "z2" : 1,
                                "x" : 2,
                                "z" : 3,
                                "y" : 4
                        },
                        "min_limits_mm": {
                            "z1": 0,
                            "z2": 0,
                            "x": 0,
                            "z": 0,
                            "y": 0
                        },
                        "max_limits_mm" : {
                                "z1" : 101,
                                "z2" : 101,
                                "x" : 514,
                                "z" : 75,
                                "y" : 260
                        },
                        "coord_direction" : {
                            "z1": -1,
                            "z2": -1,
                            "x": 1,
                            "z": -1,
                            "y": -1
                        },
                        "v_axes" : { # dictionary for quick search on which axes are vertical.
                            "z": None,
                            "z1": None,
                            "z2": None
                        },
                        "safe_height_mm": { # safe height in mm.
                            "z1": 0,
                            "z2": 0,
                            "z": 0
                        },
                        # "safe_height_mm": { # safe height in mm.
                        #     "z1": -10,
                        #     "z2": -10,
                        #     "z": -10
                        # },
                        "min_step_mm": {
                            "z1": 0.012192, #LSM100B-E03T4
                            "z2": 0.012192, #LSM100B-E03T4
                            "x": 0.127, #X-LRQ600DP-E01C
                            "z": 0.127, #X-LRQ075DP-E01C
                            "y": 0.127  #X-LRQ450DP-E01C
                        },
                        # "slide_locations": [ # indexed slide locations. Slide center.
                        #     Point({
                        #         "x": 27.65,
                        #         "y": -7.45,
                        #         "z": -7.5,
                        #         "z1": 0,
                        #         "z2": -1.75+1.5}, units="cm"),
                        #     Point({
                        #         "x": 27.65+4.18,
                        #         "y": -7.45,
                        #         "z": -7.5,
                        #         "z1": 0,
                        #         "z2": -1.75+1.5}, units="cm"),
                        #     Point({
                        #         "x": 27.65+4.18+4.18,
                        #         "y": -7.45,
                        #         "z": -7.5,
                        #         "z1": 0,
                        #         "z2": -1.75+1.5}, units="cm"),
                        # ],
                        "slide_locations": [ # indexed slide locations. Slide center.
                            Point({
                                "x": 308.55,
                                "y": -188.14,
                                "z": -68.85,
                                "z1": 0,
                                "z2": 0}, units="mm"),
                            Point({
                                "x": 308.55 + 40,
                                "y": -188.14,
                                "z": -68.85,
                                "z1": 0,
                                "z2": 0}, units="mm"),
                        ],
                        # "slide_corners": [ # indexed slide corner locations
                        #     Point({
                        #         "x": 26.45,
                        #         "y": -3.7,
                        #         "z": -7.5,
                        #         "z1": 0,
                        #         "z2": -1.75}, units="cm"),
                        #     Point({
                        #         "x": 26.45+4.18,
                        #         "y": -3.7,
                        #         "z": -7.5,
                        #         "z1": 0,
                        #         "z2": -1.75}, units="cm"),
                        #     Point({
                        #         "x": 26.45+4.18+4.18,
                        #         "y": -3.7,
                        #         "z": -7.5,
                        #         "z1": 0,
                        #         "z2": -1.75}, units="cm"),
                        # ],
                        "slide_corners": [ # indexed slide corner locations
                            Point({
                                "x": 291.35,
                                "y": -188.14,
                                "z": -68.85,
                                "z1": 0,
                                "z2": 0}, units="mm"),
                            Point({
                                "x": 291.35 + 40,
                                "y": -188.14,
                                "z": -68.85,
                                "z1": 0,
                                "z2": 0}, units="mm"),
                        ],

                        "sample_trays": {
                                1: Point({
                                    "x": 2.7,
                                    "y": 0,
                                    "z": -7.5,
                                    "z1": 0,
                                    "z2": -9.2}, units="cm"),
                                2: Point({
                                    "x": 0,
                                    "y": -2.4,
                                    "z": -7.5,
                                    "z1": 0,
                                    "z2": -9.2}, units="cm"),
                                3: Point({
                                    "x": 2.7,
                                    "y": -6.4,
                                    "z": -7.5,
                                    "z1": 0,
                                    "z2": -9.2}, units="cm"),
                                4: Point({
                                    "x": 0,
                                    "y": -10.4,
                                    "z": -7.5,
                                    "z1": 0,
                                    "z2": -9.2}, units="cm"),
                                5: Point({
                                    "x": 2.7,
                                    "y": -14.8,
                                    "z": -7.5,
                                    "z1": 0,
                                    "z2": -9.2}, units="cm")
                        },
                        "sponge location": Point({
                                "x": 40,
                                "y": -240,
                                "z": -75,
                                "z1": 0,
                                "z2": -71}, units="mm")
                        ,
                        "96 well plate bottom left": Point({
                                "x": 97.5,
                                "y": -153.5,
                                "z": -75,
                                "z1": 0,
                                "z2": -59.3}, units="mm")
                        ,
                        "home": Point({
                                "x": 0,
                                "y": 0,
                                "z": 0,
                                "z1": 0,
                                "z2": 0}, units="mm")
                        ,
                        "plus_z_buffer": Point({
                                "x": 0,
                                "y": 0,
                                "z": 35,
                                "z1": 0,
                                "z2": 0}, units="mm")
                        ,
                        "manual_vials": [
                            Point({
                            "x": 15.00,
                            "y": -237.84 + 26.093*i,
                            "z": -75,
                            "z1": 0,
                            "z2": -60.09}, units="mm") for i in range(7)
                        ]
                        ,
                        "safe_vial": Point({
                            "x": 40,
                            "y": -210,
                            "z": -75.0,
                            "z1": 0,
                            "z2": -61.5}, units="mm")
                        ,
                        "vial_platform": Point({
                            "x": 438.25,
                            "y": -256.40,
                            "z": -72.45,
                            # "z": -71.5,
                            "z1": 0,
                            "z2": 0}, units="mm")
                        ,
                        "waste_beaker": Point({
                            "x": 90.93,
                            "y": -27.51,
                            "z": -75.0,
                            "z1": 0,
                            "z2": -25.96}, units="mm")
                        }

sample_tray_ids = {"waste": 5}
rinse_volume = {"value": 1.5, "unit": "mL"}
rinse_speed = {"value": 1, "unit": "mL"}
rinse_load_volume = {"value": 1, "unit": "mL"}

backdraw_amount = {"value": 0.001, "unit": "mL"}
backdraw_speed = {"value": 0.05, "unit": "mL"}
mist_speed = {"value": 0.001, "unit": "mL"}
draw_speed = {"value": 0.05, "unit": "mL"}

# generator_power_map = {"%": np.linspace(5, 100, 20),
generator_power_map = {"%": [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100],
                       "w": [0.3, 0.6, 0.9, 1.2, 1.5, 1.8, 2.1, 2.5, 2.7, 3, 3.3, 3.7, 4, 4.3, 4.6, 4.9, 5.2, 5.5, 5.8, 6.1] }
