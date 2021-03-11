from zaber_motion import Units
import random
from zaber_motion.ascii import AxisType
try:
    from src.spraycoater.tools.dicts_lists import zaber_length_units
except ModuleNotFoundError as e:
    from spraycoater.tools.dicts_lists import zaber_length_units

# from src.spraycoater.tools.dicts_lists import zaber_length_units

convert_to_meter = {
    "nm": 1E-9,
    "um": 1E-6,
    "mm": 1E-3,
    "cm": 1E-2,
    "m": 1
}

convert_from_meter = {
    "nm": 1E9,
    "um": 1E6,
    "mm": 1E3,
    "cm": 1E2,
    "m": 1
}

class EmulatedMotorController():
    """
    Class to emulate the motor controller, so that GUI functionality
    can still be tested when not connected to any stages.
    Devices to axes relationship is 1-to-many.

    Class attributes:
        num_devices - Number of devices to emulate.
        num_axes - Number of stages to emulate.
    """
    def __init__(self, num_devices=0, num_axes=0) -> None:
        """ Initialize the emulator """
        self.num_devices = num_devices
        self.num_axes = num_axes
        self.speeds = [1]*num_axes
        self.units_list = ["nm"]*num_axes
        self.axes_list = []
        for i in range(self.num_axes):
            self.axes_list.append(EmulatedAxis(i))
        print(self.get_axis_names())
        self.positions_in_mm = [0]*num_axes

    def get_positions(self, units="native"):
        return self.positions_in_mm

    def get_units(self):
        return self.units_list

    def get_speeds(self):
        return self.speeds

    def move_relative(self, id, distance, units, wait_until_idle=False) -> None:
        """ Relative movement response """
        print(f"EmulatedMotorController::move_relative(id={id}, distance={distance}, units={units}, wait_until_idle={wait_until_idle})")
        self.positions_in_mm[id] += distance * convert_to_meter[units]*convert_from_meter["mm"]
        # print("EmulatedMotorController::move()")
        # print("id={}, distance={}, units={}".format(id, distance, units, wait_until_idle))

    def jog(self, id, speed, units, wait_until_idle=False) -> None:
        """ Jogging movement response """
        print(f"EmulatedMotorController::jog(id={id}, speed={speed}, units={units}, wait_until_idle={wait_until_idle})")
        # print("id={}, speed={}, units={}".format(id, speed, units, wait_until_idle))

    def get_num_axes(self) -> int:
        """ Returns number of detected axes """
        return self.num_axes

    def set_length_unit(self, id, unit):
        """ Set the length unit of a specific axis """
        self.units_list[id] = unit
        self.set_speed(id, self.get_speeds()[id], unit)

    def move_absolute(self, id, location, units, wait_until_idle=False) -> None:
        """ Absolute movement response """
        print(f"EmulatedMotorController::move_absolute(id={id}, location={location}, units={units}, wait_until_idle={wait_until_idle})")
        self.positions_in_mm[id] = location * convert_to_meter[units]*convert_from_meter["mm"]

    def stop(self, id) -> None:
        """ Motor stop response """
        print(f"EmulatedMotorController::stop(id={id})")

    def get_axis_names(self):
        return [axis.name for axis in self.axes_list]

    def set_speed(self, id=0, speed=0, unit="cm"):
        print(f"EmulatedMotorController::set_speed(id={id}, speed={speed}, unit={unit})")
        # print("id={}, speed={}, unit={}".format(id, speed, unit))
        self.speeds[id] = speed
        self.units_list[id] = unit

    def get_axis_types(self):
        axis_types = []
        for axis in self.axes_list:
            axis_types.append(AxisType.LINEAR)
        return axis_types

    def home_axis(self, id=0):
        print("Axis ", id+1, "homed")

    def home_all_axes(self):
        print("All axes homed")

    def is_busy(self, axis_ind):
        return self.axes_list[axis_ind].is_busy()

    def is_busy_any(self):
        return any(self.get_busy_list())

    def get_busy_list(self):
        return [False for i in range(len(self.axes_list))]

    def set_min_limit(self, id=0, limit=0, units=Units.NATIVE):
        print("Set id {} minimum to {} {}.".format(id, limit, units))

    def set_max_limit(self, id=0, limit=0, units=Units.NATIVE):
        print("Set id {} maximum to {} {}.".format(id, limit, units))

    def get_min_limit(self, id=0):
        return 0

    def get_max_limit(self, id=0):
        return 100

class EmulatedAxis():
    def __init__(self, id):
        self.name = "Axis {}".format(id)

    def wait_until_idle(self):
        pass
