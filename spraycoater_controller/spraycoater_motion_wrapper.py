from tools.dicts_lists import zaber_axis_coordinate_map_spraycoater

class SpraycoaterMotionWrapper():
    """
    The motion wrapper for spraycoater. SpraycoaterController will inherit this class for the motion control.
    This wrapper will translate from commands from system coordinates to Zaber stage movements.

    Methods of a class can be obtained by:

        method_list = [func for func in dir(self.controllers["motors"]) if callable(getattr(self.controllers["motors"], func))]
        print(method_list)

    Notable methods available to self.controllers["motors"]:
    'get_axis_names', 'get_axis_types', 'get_busy_list', 'get_num_axes',
    'get_positions', 'get_speeds', 'get_units', 'home_all_axes',
    'home_axis', 'is_busy', 'is_busy_any', 'jog',
    'move_absolute', 'move_relative', 'set_length_unit', 'set_speed', 'stop'
    """

    # def move_relative(self, id, distance, units, wait_until_idle=False) -> None:
    def move_by(self, axes=["x"], dists=[0], units="mm", wait_until_idle=False):
            if len(axes) == len(dists):
                for a, d, u in zip(axes, dists, units):
                    self.controllers["motors"].move_relative(zaber_axis_coordinate_map_spraycoater[a], d, u, wait_until_idle=False)
                if wait_until_idle:
                    for a in axes:
                        motor_id = zaber_axis_coordinate_map_spraycoater[a]
                        while self.controllers["motors"].is_busy(motor_id):
                            pass
            else:
                raise ValueError("Axis and distance list length mismatch.")
