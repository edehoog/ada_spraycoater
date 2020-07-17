#Zaber imports
from zaber_motion import Library, Units
from zaber_motion.ascii import Connection, Device, Axis, Stream, DeviceSettings
from zaber_motion.exceptions.connection_failed_exception import ConnectionFailedException
import time

class MotorController():
    def __init__(self, connection=None):
        self.connection = connection
        Library.enable_device_db_store()
        self.connection.renumber_devices()
        device_list = self.connection.detect_devices()
        print("Found {} devices".format(len(device_list)))
        print("Devices:{}".format(device_list))
        self.axes_list = []
        for device in device_list:
            for i in range(device.axis_count):
                self.axes_list.append(device.get_axis(i+1))
        print("Axes:{}".format(self.axes_list))

    def __del__(self):
        self.connection.close()

    def get_num_axes(self):
        return len(self.axes_list)

    def move(self, id, distance, units):
        #something that makes the stage move forward
        print("MotorController::move()")
        axis = self.axes_list[id]
        axis.move_relative(distance, unit=units, wait_until_idle=False)

    def jog(self, id, speed, units):
        print("MotorController::jog()")
        axis = self.axes_list[id]
        axis.move_velocity(speed, unit=units)
