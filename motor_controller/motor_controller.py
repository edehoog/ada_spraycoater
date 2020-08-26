#Zaber imports
from zaber_motion import Library
from zaber_motion import Units
from zaber_motion.ascii import Connection, Device, Axis, Stream, DeviceSettings, AxisType
from zaber_motion.exceptions.connection_failed_exception import ConnectionFailedException
from zaber_motion.exceptions.command_failed_exception import CommandFailedException
import re
from gui.tools.dicts_lists import zaber_length_units, zaber_velocity_units, zaber_ang_position_units, zaber_ang_velocity_units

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
        self.connection = connection
        Library.enable_device_db_store()
        self.connection.renumber_devices()
        device_list = self.connection.detect_devices()
        print("Found {} devices".format(len(device_list)))
        print("Devices:{}".format(device_list))
        self.speeds = []
        self.units_list = []
        self.axes_list = []
        for device in device_list:
            for i in range(device.axis_count):
                self.axes_list.append(device.get_axis(i+1))
                self.speeds.append(1)
                if device.get_axis(i+1).axis_type == AxisType.LINEAR:
                    self.units_list.append(list(zaber_length_units.keys())[0])
                elif device.get_axis(i+1).axis_type == AxisType.ROTARY:
                    self.units_list.append(list(zaber_ang_position_units.keys())[0])

        print("Axes:{}".format(self.axes_list))
        for i, axis in enumerate(self.axes_list):
            if axis.axis_type == AxisType.LINEAR:
                self.set_speed(i, 5, "cm")
            elif axis.axis_type == AxisType.ROTARY:
                self.set_speed(i, 5, "deg")
            # axis.move_min(wait_until_idle=False)
            axis.home(wait_until_idle=False)
            #axis.move_absolute(0, unit=Units.NATIVE, wait_until_idle=False)

    def __del__(self) -> None:
        """ Destructor to ensure that the connection is correctly ended. """
        self.connection.close()
        print("Motor controller connection closed.")

    def get_positions(self):
        """
        Get the position of all axes, and return them as a list.
        """
        positions = []
        for i, axis in enumerate(self.axes_list):
            if axis.axis_type == AxisType.LINEAR:
                positions.append(axis.get_position(unit=zaber_length_units[self.units_list[i]]))
            elif axis.axis_type == AxisType.ROTARY:
                positions.append(axis.get_position(unit=zaber_ang_position_units[self.units_list[i]]))
        return positions

    def get_units(self):
        # def get_units(self, axis):
        """ Get the selected length scale of each axis as a list """
        return self.units_list

    def get_speeds(self):
        """ Get the selected units of each axis as a list """
        return self.speeds

    def set_length_unit(self, id, unit):
        self.units_list[id] = unit

    def get_axis_names(self):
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
        print("MotorController::move()")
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
        print("MotorController::jog()")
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
        print("MotorController::move_absolute()")
        axis = self.axes_list[id]
        if axis.axis_type == AxisType.LINEAR:
            axis.move_absolute(location, unit=zaber_length_units[units], wait_until_idle=wait_until_idle)
        elif axis.axis_type == AxisType.ROTARY:
            axis.move_absolute(location, unit=zaber_ang_position_units[units], wait_until_idle=wait_until_idle)

    def stop(self, id) -> None:
        """
        Motor stop response

        Parameters:
            id - The id of the axis to actuate.
        """
        axis = self.axes_list[id]
        axis.stop()

    def set_speed(self, id=0, speed=0, unit="nm"):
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
            print(e)
