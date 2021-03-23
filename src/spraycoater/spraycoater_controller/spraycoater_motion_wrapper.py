# from src.spraycoater.tools.dicts_lists import zaber_length_units
from .dicts_lists import spraycoater_maps
from .point import Point, NozzlePoint
from collections import defaultdict

try:
    from src.spraycoater.tools.dicts_lists import zaber_length_units
except ModuleNotFoundError as e:
    from spraycoater.tools.dicts_lists import zaber_length_units

import logging
import numpy as np

logger = logging.getLogger(__name__)

#TODO: save coordinates
#TODO: lag after mist problem
# For now, these two conversion functions do the same thing.
# If we want to add an offset to the origin, then these two will need to be modified.
def coord_to_motor_position(axis="x", coord=0):
    """
    Convert coordinate on a given axis to motor position.
    Units do not change.
    coeffs maps the axis name to a boolean for whether to reverse the movement or not.
    """
    coeff = spraycoater_maps["coord_direction"][axis]
    return coeff * coord

def motor_position_to_coord(axis="x", pos=0):
    """
    Convert motor positions to coordinates.
    Units do not change.
    coeffs maps the axis name to a boolean for whether to reverse the movement or not.
    """
    coeff = spraycoater_maps["coord_direction"][axis]
    return coeff * pos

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
        logger.info("Returning motors to old limit values.")
        for key, val in spraycoater_maps["axis_order"].items():
            self.motors.set_min_limit(val, self.original_motor_settings["limit_min"][key])
            self.motors.set_max_limit(val, self.original_motor_settings["limit_max"][key])

    def __del__(self):
        """
        Destructor.
        Return motor limits to original values.
        Only works if we make it to the end without interruptions!
        """
        self.restore_limits()
        self.motors.close()

    def __init__(self, motors=None):
        """
        Save the old limits, and set limits appropriate for the spraycoater.
        """
        if motors is None:
            raise ValueError("No motor controller provided.")
        self.motors = motors
        self.original_motor_settings = defaultdict(dict)  # Native units
        for key, val in spraycoater_maps["axis_order"].items():
            self.original_motor_settings["limit_min"][key] = self.motors.get_min_limit(val)
            self.motors.set_min_limit(val, spraycoater_maps["min_limits_mm"][key], zaber_length_units["mm"])
            self.original_motor_settings["limit_max"][key] = self.motors.get_max_limit(val)
            self.motors.set_max_limit(val, spraycoater_maps["max_limits_mm"][key], zaber_length_units["mm"])

    def get_axis_obj(self, axis):
        """
        Convenience function to map coordinate letter (e.g. "x", "y", etc.) to the axis object.
        """
        return self.motors.axes_list[self.get_axis_ind(axis)]

    def get_axis_ind(self, axis):
        """
        Convenience function to map coordinate letter (e.g. "x", "y", etc.) to the axis index.
        """
        return spraycoater_maps["axis_order"][axis]

    def move_safe_height(self):
        """
        Move the nozzle to a safe height, and then return the original position of the motors as a dict.
        """
        prev_pos = self.get_positions(units="mm")
        v_axes = spraycoater_maps["v_axes"]
        safe_height = spraycoater_maps["safe_height_mm"]
        min_step = spraycoater_maps["min_step_mm"]
        for a in v_axes:
            #if any of the vertical axes are LOWER than safe_height by more than a step, bring them up to safe_height.
            if prev_pos[a] - safe_height[a] < -min_step[a]:
                self.move_abs(axes=[a], locs=[safe_height[a]], units=["mm"])
        self.wait_until_idle(v_axes)
        return prev_pos

    def move_by(self,
                point=None,
                wait_until_idle=False,
                safe=True):
        """
        This is the function the user should use for relative movement.
        Translate between the Point() and axes, locs, units
        """
        if point is None:
            raise ValueError("No point supplied to move_by()")
        axes = point.p.keys()
        dists = point.p.values()
        units = [point.units]*len(axes)
        if safe:
            self.move_rel_safe(axes, dists, units)
        else:
            self.move_rel(axes, dists, units, wait_until_idle)

    def move_rel(self,
                 axes=["x", "y", "z", "z1", "z2"],
                 dists=[0] * 5,
                 units=["mm"] * 5,
                 wait_until_idle=False):
        """
        Moves the nozzle by x, y, z, z1, z2.
        If no axes are given, assumes the order given by axes.
        Only iterates as far as the shortest list between axes, dists, units.
        """
        for a, d, u in zip(axes, dists, units):
            d_adj = coord_to_motor_position(a, d)  # map the coordinate to motor position.
            self.motors.move_relative(self.get_axis_ind(a), d_adj, u, wait_until_idle=False)
        if wait_until_idle:
            self.wait_until_idle(axes)

    def move_rel_safe(self,
                axes=["x", "y", "z", "z1", "z2"],
                locs=[0] * 5,
                units=["mm"] * 5):
        """
        Moves the nozzle to a specified location.
        If no axes are given, assumes the order given by axes.
        Only iterates as far as the shortest list between axes, locs, units.
        """
        prev_pos = self.move_safe_height()
        v_axes = spraycoater_maps["v_axes"]

        #clean the inputs so they are lists.
        axes = list(axes)
        locs = list(locs)

        # move only the horizontal components
        for a, d, u in zip(axes, locs, units):
            if a not in v_axes: # should always be true if v_axes is empty.
                d_adj = coord_to_motor_position(a, d)  # map the coordinate to motor position.
                self.motors.move_relative(self.get_axis_ind(a), d_adj, u, wait_until_idle=False)
        self.wait_until_idle()

        # move vertical components to their previous location or to their new locations.
        for axis in v_axes:
            unit = "mm"
            loc = prev_pos[axis]
            if axis in axes:
                unit = units[axes.index(axis)]
                loc = locs[axes.index(axis)]
            loc_adj = coord_to_motor_position(axis, loc)  # map the coordinate to motor position.
            self.motors.move_relative(self.get_axis_ind(axis), loc_adj, unit, wait_until_idle=False)
        self.wait_until_idle()

    def move_to(self,
                point=None,
                wait_until_idle=False,
                safe=True):
        if point is None:
            raise ValueError("No point supplied to move_to()")
        axes = point.p.keys()
        locs = point.p.values()
        units = [point.units]*len(axes)
        if safe:
            self.move_abs_safe(axes, locs, units)
        else:
            self.move_abs(axes, locs, units, wait_until_idle)

    def move_abs(self,
                axes=["x", "y", "z", "z1", "z2"],
                locs=[0] * 5,
                units=["mm"] * 5,
                wait_until_idle=False):
        """
        Moves the nozzle to a specified location.
        If no axes are given, assumes the order given by axes.
        Only iterates as far as the shortest list between axes, locs, units.
        """
        for a, d, u in zip(axes, locs, units):
            d_adj = coord_to_motor_position(a, d)  # map the coordinate to motor position.
            self.motors.move_absolute(self.get_axis_ind(a), d_adj, u, wait_until_idle=False)
        if wait_until_idle:
            self.wait_until_idle(axes)

    def move_abs_safe(self,
                axes=["x", "y", "z", "z1", "z2"],
                locs=[0] * 5,
                units=["mm"] * 5):
        """
        Moves the nozzle to a specified location.
        If no axes are given, assumes the order given by axes.
        Only iterates as far as the shortest list between axes, locs, units.
        """
        prev_pos = self.move_safe_height()
        v_axes = spraycoater_maps["v_axes"]

        #clean the inputs so they are lists.
        axes = list(axes)
        locs = list(locs)

        # move only the horizontal components
        for a, d, u in zip(axes, locs, units):
            if a not in v_axes: # should always be true if v_axes is empty.
                d_adj = coord_to_motor_position(a, d)  # map the coordinate to motor position.
                self.motors.move_absolute(self.get_axis_ind(a), d_adj, u, wait_until_idle=False)
        self.wait_until_idle()

        # move vertical components to their previous location or to their new locations.
        for axis in v_axes:
            unit = "mm"
            loc = prev_pos[axis]
            if axis in axes:
                unit = units[axes.index(axis)]
                loc = locs[axes.index(axis)]
            loc_adj = coord_to_motor_position(axis, loc)  # map the coordinate to motor position.
            self.motors.move_absolute(self.get_axis_ind(axis), loc_adj, unit, wait_until_idle=False)
        self.wait_until_idle()

    def home(self, axes=["x", "y", "z", "z1", "z2"], wait_until_idle=False):
        """
        Homes the given axes to their home positions.
        First homes the z-axis, to prevent any crashes, then homes in both x and y.
        Calling without any arguments will home all stages.
        """
        homing_order = [[],[]]
        v_axes = spraycoater_maps["v_axes"]
        for a in axes:
            if a in v_axes:
                homing_order[0].append(a)
            else:
                homing_order[1].append(a)
        for homing_list in homing_order:
            for a in homing_list:
                self.motors.home_axis(self.get_axis_ind(a))
            if wait_until_idle:
                self.wait_until_idle(homing_list)

    def wait_until_idle(self, axes=["x", "y", "z", "z1", "z2"]):
        """
        Wait for axes to go idle.
        WARNING, WHEN WAITING FOR IDLE, STOPS CANNOT BE ISSUED.
        """
        for a in axes:
            self.get_axis_obj(a).wait_until_idle()

    def stop(self, axes=["x", "y", "z", "z1", "z2"]):
        """
        Stops the given axes.
        Calling without argument will stop all axes.
        """
        for a in axes:
            self.motors.stop(self.get_axis_ind(a))

    def is_busy_motors(self, axes=["x", "y", "z", "z1", "z2"]):
        """
        Returns whether any of the given axes are busy.
        """
        for a in axes:
            if self.get_axis_obj(a).is_busy():
                return True
        return False

    def get_positions(self, axes=["x", "y", "z", "z1", "z2"], units="native"):
        """
        Return positions of given axes. With no argument, returns positions in device native units.
        """
        positions = self.motors.get_positions(units=units)
        coord_positions = [motor_position_to_coord(a, positions[self.get_axis_ind(a)]) for a in axes]
        return dict(zip(axes, coord_positions))

    def get_current_point(self):
        loc = self.get_positions(units="mm")
        return Point(loc, units="mm")

    def prepare_trajectory(self, trajectory_points, speed, height):
        """
        Prepare the stream and buffer for a user defined trajectory.
        Current implementation does not include Z heights in trajectory, will be performed at whatever Z-height the nozzle is at.
        Constant linear nozzle speed will be maintained throughout the trajectory.
        Args:
            trajectory_points: Numpy array or other iterable with shape [[x0,y0], [x1,y1], ..., [xn, yn]].
                               Defines the trajectory that will be taken by the nozzle tip.
                               x, y are floats measured in mm.
            speed: the linear speed of the nozzle to maintain, in mm/s
        """

        # points = np.array((x, y)).T
        for i, point in enumerate(trajectory_points):
            # motor.set_speed_stream([5, 5])
            # skip the first item
            if i > 0:
                # Get the unit vector from previous point to here.
                vector = point - trajectory_points[i-1]
                unit_vector = vector/np.linalg.norm(vector)
                # scale the unit vector by the velocity to obtain constant speed.
                unit_vel = unit_vector*speed
                # Change the speed of the motors by the absolute value of the unit_velocity vector.
                self.motors.set_speed_stream([np.abs(unit_vel[0]), np.abs(unit_vel[1])])
                # add the point in question to the stream
                self.motors.move_absolute_stream(point)

        first_point = NozzlePoint({"x": trajectory_points[0][0], "y": trajectory_points[0][1], "z": height}, "mm")
        self.move_to(first_point, wait_until_idle=True)

    def start_trajectory(self):
        self.motors.start_stream_movements()