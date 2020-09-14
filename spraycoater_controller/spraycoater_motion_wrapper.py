from tools.dicts_lists import spraycoater_maps, zaber_length_units
from collections import defaultdict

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

    def restore_limits(self):
        """
        Return motor limits to its original values.
        """
        print("Returning motors to old limit values.")
        c = self.controllers["motors"]
        print(self.original_motor_settings)
        for key, val in spraycoater_maps["coordinates"].items():
            c.set_min_limit(val, self.original_motor_settings["limit_min"][key])
            c.set_max_limit(val, self.original_motor_settings["limit_max"][key])
            # axis = c.axes_list[val]
            # axis.settings.set("limit.min", self.original_motor_settings["limit_min"][key])
            # axis.settings.set("limit.max", self.original_motor_settings["limit_max"][key])


    # def __del__(self):
    #     """
    #     Return motor limits to original values.
    #     Only works if we make it to the end without interruptions!
    #     """
    #     print("Returning motors to old limit values.")
    #     c = self.controllers["motors"]
    #     for key, val in spraycoater_maps["coordinates"].items():
    #         axis = c.axes_list[val]
    #         axis.settings.set("limit.min", self.original_motor_settings["limit_min"][key])
    #         axis.settings.set("limit.max", self.original_motor_settings["limit_max"][key])

    def init_motors(self):
        """
        Save the old limits, and set limits appropriate for the spraycoater.
        """
        self.original_motor_settings = defaultdict(dict)  # Native units
        c = self.controllers["motors"]
        for key, val in spraycoater_maps["coordinates"].items():
            # axis = c.axes_list[val]

            # self.original_motor_settings["limit_min"][key] = axis.settings.get("limit.min")
            self.original_motor_settings["limit_min"][key] = c.get_min_limit(val)
            c.set_min_limit(val, spraycoater_maps["min_limits_mm"][key], zaber_length_units["mm"])
            # axis.settings.set("limit.min", spraycoater_maps["min_limits_mm"][key], zaber_length_units["mm"])

            self.original_motor_settings["limit_max"][key] = c.get_max_limit(val)
            # self.original_motor_settings["limit_max"][key] = axis.settings.get("limit.max")
            # axis.settings.set("limit.max", spraycoater_maps["max_limits_mm"][key], zaber_length_units["mm"])
            c.set_max_limit(val, spraycoater_maps["max_limits_mm"][key], zaber_length_units["mm"])

    def get_axis_obj(self, coordinate):
        """
        Convenience function to map coordinate letter (e.g. "x", "y", etc.) to the axis object.
        """
        return self.controllers["motors"].axes_list[self.get_axis_ind(coordinate)]

    def get_axis_ind(self, coordinate):
        """
        Convenience function to map coordinate letter (e.g. "x", "y", etc.) to the axis index.
        """
        return spraycoater_maps["coordinates"][coordinate]

    def move_by(self, axes=["x","y","z","z1","z2"], dists=[0]*5, units=["mm"]*5, wait_until_idle=False):
        """
        Moves the nozzle by x, y, z, z1, z2.
        If no axes are given, assumes the order given by axes.
        Only iterates as far as the shortest list between axes, dists, units.
        """
        for a, d, u in zip(axes, dists, units):
            self.controllers["motors"].move_relative(self.get_axis_ind(a), d, u, wait_until_idle=False)
        if wait_until_idle:
            self.wait_until_idle(axes)

    def move_to(self, axes=["x","y","z","z1","z2"], locs=[0]*5, units=["mm"]*5, wait_until_idle=False):
        """
        Moves the nozzle to a specified location.
        If no axes are given, assumes the order given by axes.
        Only iterates as far as the shortest list between axes, locs, units.
        """
        for a, d, u in zip(axes, locs, units):
            self.controllers["motors"].move_absolute(self.get_axis_ind(a), d, u, wait_until_idle=False)
        if wait_until_idle:
            self.wait_until_idle(axes)

    def home(self, axes=["x","y","z","z1","z2"], wait_until_idle=False):
        """
        Homes the given axes to their home positions.
        First homes the z-axis, to prevent any crashes, then homes in both x and y.
        Calling without any arguments will home all stages.
        """
        homing_order = [[],[]]
        for a in axes:
            if "z" in a:
                homing_order[0].append(a)
            else:
                homing_order[1].append(a)
        for homing_set in homing_order:
            for a in homing_set:
                self.controllers["motors"].home_axis(self.get_axis_ind(a))
            if wait_until_idle:
                self.wait_until_idle(homing_set)

    def wait_until_idle(self, axes=["x","y","z","z1","z2"]):
        """
        Wait for axes to go idle.
        WARNING, WHEN WAITING FOR IDLE, STOPS CANNOT BE ISSUED.
        """
        for a in axes:
            self.get_axis_obj(a).wait_until_idle()

    def stop(self, axes=["x","y","z","z1","z2"]):
        """
        Stops the given axes.
        Calling without argument will stop all axes.
        """
        for a in axes:
            self.controllers["motors"].stop(self.get_axis_ind(a))

    def is_busy_motors(self, axes=["x","y","z","z1","z2"]):
        """
        Returns whether any of the given axes are busy.
        """
        for a in axes:
            if self.get_axis_obj(a).is_busy():
                return True
        return False

    def get_positions(self, axes=["x","y","z","z1","z2"]):
        """
        Return positions of given axes.
        """
        positions = self.controllers["motors"].getpositions()
        return [positions[self.get_axis_ind(a)] for a in axes]
