from .point import Point, NozzlePoint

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
                            NozzlePoint({
                                "x": 291.35,
                                "y": -188.14,
                                "z": -68.85,
                                "z1": 0,
                                "z2": 0}, units="mm"),
                            NozzlePoint({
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
                        "home": NozzlePoint({
                                "x": 0,
                                "y": 0,
                                "z": 0}, units="mm")
                        ,
                        "plus_z_buffer": Point({
                                "x": 0,
                                "y": 0,
                                "z": 35,
                                "z1": 0,
                                "z2": 0}, units="mm")
                        ,
                        "manual_vials": [
                            NozzlePoint({
                            "x": 15.00,
                            "y": -237.84 + 26.093*i,
                            "z": -135.09}, units="mm") for i in range(7)
                        ]
                        ,
                        "vial_platform": NozzlePoint({
                            "x": 439.5,
                            "y": -256.40,
                            "z": -74}, units="mm")
                        ,
                        "waste_beaker": NozzlePoint({
                            "x": 90.93,
                            "y": -27.51,
                            "z": -100.96}, units="mm")
                        ,
                        # This is currently the waste beaker location, change when location fixed.
                        "ultrasonic_bath_needle_dip": NozzlePoint({
                            "x": 90.93,
                            "y": -27.51,
                            "z": -100.96}, units="mm")
                        ,
                        # This is currently the waste beaker location, change when location fixed.
                        "ultrasonic_bath_nozzle_dip": NozzlePoint({
                            "x": 90.93,
                            "y": -27.51,
                            "z": -100.96}, units="mm")
                        ,
                        "sample_draw_intermediate": NozzlePoint({
                            "x": 200,
                            "y": 0,
                            "z": 0}, units="mm")
                    }
