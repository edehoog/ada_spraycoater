from .point import Point, NozzlePoint

spraycoater_points = {
                        "slide_locations": [ # indexed slide locations. Slide center.
                            Point({
                                "x": 308.55,
                                "y": -188.14,
                                "z": -71,
                                "z1": 0,
                                "z2": 0}, units="mm"),
                            Point({
                                "x": 308.55 + 40,
                                "y": -188.14,
                                "z": -71,
                                "z1": 0,
                                "z2": 0}, units="mm"),
                        ],
                        "slide_corners": [ # indexed slide corner locations
                            NozzlePoint({
                                "x": 327-40,
                                "y": -186,
                                "z": -68.5,
                                "z1": 0,
                                "z2": -68.2}, units="mm"),
                            NozzlePoint({
                                "x": 327,
                                "y": -186,
                                "z": -68.5,
                                "z1": 0,
                                "z2": 0}, units="mm"),
                        ],
                        "sample_trays": { # No longer used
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
                        "sponge location": Point({ # No longer used
                                "x": 40,
                                "y": -240,
                                "z": -75,
                                "z1": 0,
                                "z2": -71}, units="mm")
                        ,
                        "96 well plate bottom left": Point({ # No longer used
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
                        "manual_vials": [ # No longer used
                            NozzlePoint({
                            "x": 15.00,
                            "y": -237.84 + 26.093*i,
                            "z": -135.09}, units="mm") for i in range(7)
                        ]
                        ,
                        "vial_platform": NozzlePoint({
                            "x": 439.5,
                            "y": -218.5,
                            "z": -71.8}, units="mm")
                        ,
                        "waste_beaker": NozzlePoint({
                            "x": 320.00,
                            "y": -175.00,
                            "z": -101.00}, units="mm")
                        ,
                        "bath_needle_dip": NozzlePoint({ # No longer used
                            "x": 504,
                            "y": -60,
                            "z": -71}, units="mm")
                        ,
                        "bath_nozzle_dip": NozzlePoint({ # No longer used
                            "x": 504,
                            "y": -60,
                            "z": -81}, units="mm")
                        ,
                        "sample_draw_intermediate": NozzlePoint({ # No longer used
                            "x": 200,
                            "y": 0,
                            "z": 0}, units="mm")
                    }
