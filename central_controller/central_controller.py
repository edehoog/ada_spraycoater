#Python package imports
import json
import serial
import threading
from collections import defaultdict
import sys
import glob
import time

#Zaber imports
from zaber_motion import Units
from zaber_motion.ascii import Connection
from zaber_motion.exceptions.connection_failed_exception import ConnectionFailedException

#Local imports
from motor_controller import MotorController, EmulatedMotorController
from hot_plate_controller import HotPlateController, EmulatedHotPlateController
from nidaq_controller import NIDAQController, EmulatedNIDAQController
from arduino_controller import ArduinoController, EmulatedArduinoController
from peristaltic_controller import PeristalticController

class CentralController():
    """
    Main class for central control, based on the old GUIController, but
    without all the fuss for starting and maintaining an active GUI.
    """
    def __init__(self) -> None:
        """
        Initialise the various controllers.
        """
        self.controllers = {}

    def init_all(self) -> None:
        self.init_motors()
        self.init_hot_plate()
        self.init_nidaq()
        self.init_arduino()
        self.init_peristaltic()

    def init_nidaq(self) -> None:
        """
        Start the connection to the NIDAQ module. If no module is detected,
        use an emulated module.
        """
        try:
            self.controllers["nidaq"] = NIDAQController()
        except Exception as e:
            print(e)
            print("Continuing using emulated NIDAQ controller")
            self.controllers["nidaq"] = EmulatedNIDAQController()

    def init_hot_plate(self) -> None:
        """
        Start the connection to the hot plate. If no hot plate is detected,
        use an emulated hot plate.
        """
        try:
            self.controllers["hot_plate"] = HotPlateController()
            self.controllers["hot_plate"].connect("COM3")
        except Exception as e:
            print(e)
            print("Continuing using emulated hot plate controller.")
            self.controllers["hot_plate"] = EmulatedHotPlateController()


    def init_motors(self) -> None:
        """
        Start the Zaber connection, and initialise the motor controller.
        If no stages are connected, initialise an emulated motor controller.
        """
        try:
            # connection = Connection.open_serial_port("COM8") # For Daniel's CAD PC
            # connection = Connection.open_serial_port("COM7") # For spraycoater PC
            connection = Connection.open_serial_port("COM15") # For spraycoater PC, anker hub #2
            # connection = Connection.open_serial_port("COM5") # For imaging station PC
            # connection = Connection.open_serial_port("/dev/ttyACM0")
            self.controllers["motors"] = MotorController(connection)
        except ConnectionFailedException as e:
            print(e)
            print("Continuing using emulated motor controller.")
            self.controllers["motors"] = EmulatedMotorController(num_devices=1, num_axes=5)

    def init_peristaltic(self) -> None:
        """
        Start the ISMATEC Reglo ICC peristaltic pump connection
        TODO: if failed, start an emulated controller.
        """
        try:
            self.controllers["peristaltic"] = PeristalticController()
            # self.controllers["peristaltic"].connect("COM4") # On AdaMEA PC with RS232 card.
            # self.controllers["peristaltic"].connect("/dev/ttyUSB0") # On Ubuntu
            self.controllers["peristaltic"].setup_init()
        except Exception as e:
            print(e)
            print("No peristaltic detected.")

    def init_arduino(self) -> None:
        """
        Start the arduino serial connection.
        If failed, use an emulated controller isntead.
        """
        try:
            self.controllers["arduino"] = ArduinoController()
            # self.controllers["arduino"].connect("COM9")
            self.controllers["arduino"].connect("COM13") #Spraycoater PC, anker HUB #4
            self.controllers["arduino"].setup_init()
        except Exception as e:
            print(e)
            print("No arduino detected.")
            self.controllers["arduino"] = EmulatedArduinoController()

    # def test_sequence(self) -> None:
    #     self.controllers["motors"].move_absolute(0, 5, "cm", wait_until_idle=False)
    #     self.controllers["peristaltic"].set_channel_mode(1, "RPM")
    #     self.controllers["peristaltic"].set_channel_rpm(1, 50)
    #     self.controllers["peristaltic"].start(1)
    #     while(self.controllers["motors"].is_busy(0)):
    #         print(self.controllers["motors"].get_positions()[0])
    #     self.controllers["peristaltic"].stop(1)
    #     time.sleep(1)
    #     self.controllers["peristaltic"].set_channel_mode(1, "Volume (fixed rate)")
    #     self.controllers["peristaltic"].set_channel_volume(1, 10, "uL")
    #     self.controllers["peristaltic"].start(1)
    #     self.controllers["motors"].move_absolute(0, 2.5, "cm", wait_until_idle=False)
    #     while(self.controllers["peristaltic"].is_busy_any()):
    #         print("Dispensing...")
    #     self.controllers["peristaltic"].stop(1)
    #     time.sleep(1)
    #     self.controllers["motors"].home_axis(id=0)
    #     print("Finished sequence.")
    #     return
