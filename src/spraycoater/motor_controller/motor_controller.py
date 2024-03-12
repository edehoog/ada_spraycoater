#Zaber imports
from zaber_motion import Library
from zaber_motion import Units, Measurement
from zaber_motion.ascii import AxisType
from zaber_motion.exceptions.command_failed_exception import CommandFailedException
import re
import time
import threading

try:
    from src.spraycoater.tools.dicts_lists import zaber_length_units, zaber_velocity_units, zaber_ang_position_units, zaber_ang_velocity_units
    from src.spraycoater.spraycoater_controller.dicts_lists import spraycoater_maps
except ModuleNotFoundError as e:
    from spraycoater.tools.dicts_lists import zaber_length_units, zaber_velocity_units, zaber_ang_position_units, zaber_ang_velocity_units
    from spraycoater.spraycoater_controller.dicts_lists import spraycoater_maps
import logging

logger = logging.getLogger(__name__)

class MotorController():
    """
    Class to emulate the motor controller, so that GUI functionality
    can still be tested when not connected to any stages.
    Devices to axes relationship is 1-to-many.

    Class attributes:
        axes_list - list of connected axes. Typically commands will be
        issued through here, looking for the correct axis be indexing.
    """
    def __init__(self, connection=None) -> None:
        """
        Initialise the motor controller and start a connection to
        all connected Zaber devices.

        Parameters:
            connection - Zaber connection object for communication.
        """
        logger.debug("Initialise motors...")
        self.connection = connection
        Library.enable_device_db_store()
        self.connection.renumber_devices()
        device_list = self.connection.detect_devices()
        logger.debug("{} motor devices:{}".format(len(device_list), device_list))
        self.speeds = []
        self.units_list = []
        self.axes_list = []
        for device in device_list:
            for i in range(device.axis_count):
                self.axes_list.append(device.get_axis(i+1))
                self.speeds.append(50) #10mm/s starting speed. Maybe get this from a config file later on.
                if device.get_axis(i+1).axis_type == AxisType.LINEAR:
                    self.units_list.append(list(zaber_length_units.keys())[2]) # initialize with mm units
                elif device.get_axis(i+1).axis_type == AxisType.ROTARY:
                    self.units_list.append(list(zaber_ang_position_units.keys())[0])
        self.streams = {}
        self.buffers = {}
        logger.debug("{} motor axes:{}".format(len(self.axes_list), self.axes_list))

    def create_streams_and_buffers(self):
        # Erase previous stream if it already exists.
        if self.streams:
            for key in self.streams.keys():
                self.streams[key].disable()
                self.buffers[key].erase()
        device_list = self.connection.detect_devices()
        for key, val in spraycoater_maps["device_order"].items():
            if key == "x" or key == "y":
                device = device_list[val]
                stream = device.get_stream(1) # Stream number 1 on this device
                stream.disable()
                buffer = device.get_stream_buffer(1) # Stream buffer number 1 on this device
                buffer.erase()
                time.sleep(0.1)
                stream.setup_store(buffer, 1)
                self.streams[key] = stream
                self.buffers[key] = buffer

        # Add in wait so that the streams trigger at the same time
        # self.streams["x"].wait(20, Units.TIME_MILLISECONDS)


    def start_stream_movements(self):
        logger.debug(self.streams)
        logger.debug(self.buffers)
        for key in self.streams.keys():
            buffer = self.buffers[key]
            stream = self.streams[key]
            content = buffer.get_content()
            logger.debug(key, content)
            logger.debug(f"{key} stream instruction queue: {content}.")
            stream.disable()
            stream.setup_live(1)

        keys = ["x", "y"] # Try to start the streams at roughly the same time.
        for key in keys:
            self.streams[key].call(self.buffers[key])

    def move_relative_stream(self, point):
        dir_coeff = spraycoater_maps["coord_direction"]
        self.streams["x"].line_relative(Measurement(dir_coeff["x"]*point[0], Units.LENGTH_MILLIMETRES))
        self.streams["y"].line_relative(Measurement(dir_coeff["y"]*point[1], Units.LENGTH_MILLIMETRES))

    def move_absolute_stream(self, point):
        dir_coeff = spraycoater_maps["coord_direction"]
        self.streams["x"].line_absolute(Measurement(dir_coeff["x"]*point[0], Units.LENGTH_MILLIMETRES))
        self.streams["y"].line_absolute(Measurement(dir_coeff["y"]*point[1], Units.LENGTH_MILLIMETRES))

    def set_speed_stream(self, speeds):
        self.streams["x"].set_max_speed(speeds[0], Units.VELOCITY_MILLIMETRES_PER_SECOND)
        self.streams["y"].set_max_speed(speeds[1], Units.VELOCITY_MILLIMETRES_PER_SECOND)

    def close(self):
        """
        Close the connection
        """
        self.connection.close()

    def get_positions(self, units=None):
        """
        Get the position of all axes, and return them as a list.
        """
        if units is None:
            units_list = self.units_list
        else:
            units_list = [units]*len(self.axes_list)
        positions = []
        for i, axis in enumerate(self.axes_list):
            if axis.axis_type == AxisType.LINEAR:
                positions.append(axis.get_position(unit=zaber_length_units[units_list[i]]))
            elif axis.axis_type == AxisType.ROTARY:
                positions.append(axis.get_position(unit=zaber_ang_position_units[units_list[i]]))
        return positions

    def get_units(self):
        """ Get the selected length scale of each axis as a list """
        return self.units_list

    def get_speeds(self):
        """ Get the selected speeds of each axis as a list """
        speeds = []
        for i, axis in enumerate(self.axes_list):
            # Get the speed in device native units, convert to the ones we want to use.
            unit = self.units_list[i]
            if axis.axis_type == AxisType.LINEAR:
                speeds.append(axis.settings.get("maxspeed", unit=zaber_velocity_units[unit]))
            elif axis.axis_type == AxisType.ROTARY:
                speeds.append(axis.settings.get("maxspeed", unit=zaber_ang_velocity_units[unit]))
        return speeds

    def set_length_unit(self, id, unit):
        """ Set the length unit of a specific axis """
        self.units_list[id] = unit
        self.set_speed(id, self.get_speeds()[id], unit)

    def get_axis_names(self):
        """ Get the names of the axes as a list. """
        long_names = self.axes_list
        short_names = []
        for name in long_names:
            s = str(name)
            result = re.search("\(([^\)]+)\)", s)
            short_names.append(result.group(1))
        return short_names

    def get_axis_types(self):
        axis_types = []
        for axis in self.axes_list:
            axis_types.append(axis.axis_type)
        return axis_types

    def get_num_axes(self) -> int:
        """ Accessor for the number of axes. """
        return len(self.axes_list)

    def move_relative(self, id, distance, units, wait_until_idle=False) -> None:
        """
        Relative movement response

        Parameters:
            id - The id of the axis to actuate.
            distance - The distance to move the axis.
            units - The units associated with the mvoement.
            wait_until_idle - Whether to be blocking or non-blocking.
        """
        logger.debug("MotorController::move()")
        axis = self.axes_list[id]
        if axis.axis_type == AxisType.LINEAR:
            axis.move_relative(distance, unit=zaber_length_units[units], wait_until_idle=wait_until_idle)
        elif axis.axis_type == AxisType.ROTARY:
            axis.move_relative(distance, unit=zaber_ang_position_units[units], wait_until_idle=wait_until_idle)

    def jog(self, id, speed, units) -> None:
        """
        Jogging movement response

        Parameters:
            id - The id of the axis to actuate.
            speed - The speed at which to move the axis.
            units - The units associated with the mvoement.
            wait_until_idle - Whether to be blocking or non-blocking.
        """
        logger.debug("MotorController::jog()")
        axis = self.axes_list[id]
        if axis.axis_type == AxisType.LINEAR:
            axis.move_velocity(speed, unit=zaber_velocity_units[units])
        elif axis.axis_type == AxisType.ROTARY:
            axis.move_velocity(speed, unit=zaber_ang_velocity_units[units])

    def move_absolute(self, id, location, units, wait_until_idle=False) -> None:
        """
        Absolute movement response

        Parameters:
            id - The id of the axis to actuate.
            location - The location to move the axis.
            units - The units associated with the mvoement.
            wait_until_idle - Whether to be blocking or non-blocking.
        """
        #("MotorController::move_absolute()")
        axis = self.axes_list[id]
        try:
            if axis.axis_type == AxisType.LINEAR:
                axis.move_absolute(location, unit=zaber_length_units[units], wait_until_idle=wait_until_idle)
            elif axis.axis_type == AxisType.ROTARY:
                axis.move_absolute(location, unit=zaber_ang_position_units[units], wait_until_idle=wait_until_idle)
        except CommandFailedException as e:
            logger.info(e)

    def stop(self, id) -> None:
        """
        Motor stop response

        Parameters:
            id - The id of the axis to actuate.
        """
        logger.debug(f"MotorController::stop motor {id}")
        axis = self.axes_list[id]
        axis.stop()

    def set_speed(self, id=0, speed=0, unit="nm"):
        """
        Set the speed of the motor, via the maxspeed setting.

        Parameters:
            id - The id of the axis to actuate.
        """
        try:
            axis = self.axes_list[id]
            if axis.axis_type == AxisType.LINEAR:
                speed_in_native = axis.settings.convert_to_native_units("maxspeed",
                                                speed, zaber_velocity_units[unit])
            elif axis.axis_type == AxisType.ROTARY:
                speed_in_native = axis.settings.convert_to_native_units("maxspeed",
                                                speed, zaber_ang_velocity_units[unit])
            axis.settings.set("maxspeed", speed_in_native)
            self.speeds[id] = speed
        except CommandFailedException as e:
            logger.debug("Set speed failed, speed: {}, unit: {}".format(speed, unit))

    def home_axis(self, id=0, wait_until_idle=False):
        """
        Homing sequence for single axis at preset homing speed. Moves stage to home limit sensor, then to "0" position.
        Existing motor speed value will be preserved and rewritten to the motor after the homing sequence.

        Parameters:
            id - Motor ID associated with axis to be homed

            INTERNAL:
            home_speed - Speed at which the stage will move to home *NOTE: HARD-CODED*
            unit - Units for the homing speed *NOTE: HARD-CODED*
        """
        # Save existing speed, if any
        curr_speed = self.speeds[id]
        curr_unit = self.units_list[id]

        # Assign homing speeds and units
        axis = self.axes_list[id]
        if axis.axis_type == AxisType.LINEAR:
            home_speed = 5
            unit = "cm"
        elif axis.axis_type == AxisType.ROTARY:
            home_speed = 5
            unit = "deg"

        # Home axis and move to "0" position
        self.set_speed(id, home_speed, unit)
        axis.home(wait_until_idle=wait_until_idle)

    def home_all_axes(self, *args):
        """
        Homing sequence for ALL axes at homing speed.  Moves each stage to home limit sensor, then to "0" position.
        Preserves and restores pre-existing motor speed and unit values.

        Parameters:
            INTERNAL:
            home_speed - Speed at which the stage will move to home *NOTE: HARD-CODED*
            unit - Units for the homing speed *NOTE: HARD-CODED*
        """

        # Preserve existing speed & units
        curr_speeds = self.speeds.copy()
        curr_units = self.units_list.copy()

        homing_order = [[],[],[]]
        v_axes = spraycoater_maps["v_axes"]
        for a in spraycoater_maps["axis_order"].keys(): # For all motors
            if a in v_axes:
                homing_order[0].append(a)
            elif a is "x": # home x axis before other horizontal axes
                homing_order[1].append(a)
            else:
                homing_order[2].append(a)
        for homing_list in homing_order:
            for a in homing_list:
                i = spraycoater_maps["axis_order"][a]
                axis = self.axes_list[i]
                if axis.axis_type == AxisType.LINEAR:
                    home_speed = 50
                    unit = "mm"
                self.set_speed(i, home_speed, unit)
                axis.home(wait_until_idle=False)
            while self.is_busy_any():
                # wait until this set of homes is done.
                pass

        # Move to 0 position
        for axis in self.axes_list:
            axis.wait_until_idle()      # ensures that move to 0 occurs AFTER full homing
            axis.move_absolute(0, unit=Units.NATIVE, wait_until_idle=False)

        # Restore speeds and units
        for i, axis in enumerate(self.axes_list):
            axis.wait_until_idle()
            self.set_speed(i, curr_speeds[i], curr_units[i])

    def is_busy(self, axis_ind):
        return self.axes_list[axis_ind].is_busy()

    def is_busy_any(self):
        return any(self.get_busy_list())

    def get_busy_list(self):
        return [self.is_busy(i) for i in range(len(self.axes_list))]

    def set_min_limit(self, id=0, limit=0, units=Units.NATIVE):
        axis = self.axes_list[id]
        axis.settings.set("limit.min", limit, units)

    def set_max_limit(self, id=0, limit=0, units=Units.NATIVE):
        axis = self.axes_list[id]
        axis.settings.set("limit.max", limit, units)

    def get_min_limit(self, id=0):
        axis = self.axes_list[id]
        return axis.settings.get("limit.min")

    def get_max_limit(self, id=0):
        axis = self.axes_list[id]
        return axis.settings.get("limit.max")
