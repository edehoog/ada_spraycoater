from .point import Point

spraycoater_points = {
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
