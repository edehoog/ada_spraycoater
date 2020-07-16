#Zaber imports
from zaber_motion import Library, Units
from zaber_motion.ascii import Connection, Device, Axis, Stream, DeviceSettings
from zaber_motion.exceptions.connection_failed_exception import ConnectionFailedException

class MotorController():
    def __init__(self):
        Library.enable_device_db_store()
        #First thing we want to do is find and connect to all stages via serial comms.
        try:
            with Connection.open_serial_port("/dev/ttyACM0") as connection:
                device_list = connection.detect_devices()
                print("Found {} devices".format(len(device_list)))
                print("Devices:{}".format(device_list))
        except ConnectionFailedException as e:
            print(e)
            print("Continuing without connecting to a motor.")


    def move(self):
        #something that makes the stage move forward
        print('MotorController::move()')
        pass

    def jog(self):
        print('MotorController::jog()')
        pass
