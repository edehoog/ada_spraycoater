#Zaber imports
from zaber_motion import Library, Units
from zaber_motion.ascii import Connection, Device, Axis, Stream, DeviceSettings
from zaber_motion.exceptions.connection_failed_exception import ConnectionFailedException
import time

class MotorController():
    def __init__(self):
        Library.enable_device_db_store()
        #First thing we want to do is find and connect to all stages via serial comms.
        try:
            self.connection = Connection.open_serial_port("/dev/ttyACM0")
            self.connection.renumber_devices()
            device_list = self.connection.detect_devices()
            print("Found {} devices".format(len(device_list)))
            print("Devices:{}".format(device_list))
            self.axes_list = []
            for device in device_list:
                for i in range(device.axis_count):
                    self.axes_list.append(device.get_axis(i+1))
            print("Axes:{}".format(self.axes_list))
        except ConnectionFailedException as e:
            print(e)
            print("Continuing without connecting to a motor.")

    def __del__(self):
        self.connection.close()

    def move(self, id, distance, units):
        #something that makes the stage move forward
        print('MotorController::move()')
        axis = self.axes_list[id]
        axis.move_relative(distance, unit=units, wait_until_idle=False)

    def jog(self, id, speed, units):
        print('MotorController::jog()')
        axis = self.axes_list[id]
        axis.move_velocity(speed, unit=units)
