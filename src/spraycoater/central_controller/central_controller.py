# Python package imports
from ftdi_serial import Serial as FTDISerial

# Zaber imports
from zaber_motion.ascii import Connection
from zaber_motion.exceptions.connection_failed_exception import ConnectionFailedException

# Local imports
try:
    from src.spraycoater.motor_controller import MotorController, EmulatedMotorController
    from src.spraycoater.nidaq_controller import NIDAQController, EmulatedNIDAQController
    from src.spraycoater.arduino_controller import ArduinoController, EmulatedArduinoController
    from src.spraycoater.spraycoater_controller import SpraycoaterController
    try:
        from src.spraycoater.cavro_controller import CavroController
    except ImportError as e:
        print(e)
        print("Importing EmulatedCavroController instead.")
        from src.spraycoater.cavro_controller import EmulatedCavroController
except ModuleNotFoundError as e:
    from spraycoater.motor_controller import MotorController, EmulatedMotorController
    from spraycoater.nidaq_controller import NIDAQController, EmulatedNIDAQController
    from spraycoater.arduino_controller import ArduinoController, EmulatedArduinoController
    from spraycoater.spraycoater_controller import SpraycoaterController
    from spraycoater.cavro_controller import CavroController
    from spraycoater.cavro_controller import EmulatedCavroController

from unittest.mock import MagicMock
import logging
import os
import sys
import time
import coloredlogs

class CentralController():
    """
    Main class for central control, based on the old GUIController, but
    without all the fuss for starting and maintaining an active GUI.
    """
    def __init__(self):
        self._start_timestamp = time.strftime("%Y%m%d_%H%M%S")
        self.controllers = {}
        self._running = True
        self.init_logging()
        logging.warning("HELLO")

    def init_logging(self):
        logger = logging.getLogger()
        # logging.getLogger('matplotlib.font_manager').disabled = True
        # logging.getLogger('pyvisa').disabled = True
        logger.setLevel(logging.DEBUG)
        path = os.path.join("logs", self._start_timestamp+".txt")
        if not os.path.exists(path):
            os.makedirs(path, exist_ok=True)
        output_file_handler = logging.FileHandler(path)
        stdout_handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter('%(asctime)s::%(levelname)s::%(message)s', '%Y-%m-%d %H:%M:%S')
        output_file_handler.setFormatter(formatter)
        stdout_handler.setFormatter(formatter)
        logger.addHandler(output_file_handler)
        logger.addHandler(stdout_handler)

        coloredlogs.install(level='DEBUG', logger=logger)
    def init_all(self) -> None:
        self.init_motors()
        self.init_nidaq()
        self.init_arduino()
        self.init_cavro()
        self.init_spraycoater()

    def init_spraycoater(self) -> None:
        """
        Start the spraycoater_controller, a container that has access to all other instantiated controllers.
            ...including itself. Be careful here!
        """
        # SpraycoaterController doesn't do any connecting so it shouldn't fail.
        # No need for try/except
        self.controllers["spraycoater"] = SpraycoaterController(self.controllers)

    def init_cavro(self) -> None:
        """
        Start the connection to the Cavro pump(s). If no connection is created, do not create a CavroController.
        """
        try:
            s = FTDISerial(baudrate=9600)
            self.controllers["cavro"] = CavroController(s)
        except Exception as e:
            print(e)
            print("Continuing using emulated CavroController")
            self.controllers["cavro"] = MagicMock()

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

    def init_motors(self) -> None:
        """
        Start the Zaber connection, and initialise the motor controller.
        If no stages are connected, initialise an emulated motor controller.
        """
        try:
            connection = Connection.open_serial_port("COM5")  # Bismuth PC.
            self.controllers["motors"] = MotorController(connection)
        except ConnectionFailedException as e:
            print(e)
            print("Continuing using emulated motor controller.")
            self.controllers["motors"] = EmulatedMotorController(num_devices=1, num_axes=5)

    def init_arduino(self) -> None:
        """
        Start the arduino serial connection.
        If failed, use an emulated controller instead.
        """
        try:
            self.controllers["arduino"] = ArduinoController()
            # self.controllers["arduino"].connect("COM4") # Bismuth PC.
            self.controllers["arduino"].setup_init()
            return self.controllers["arduino"]
        except Exception as e:
            print(e)
            print("No arduino detected, emulated Arduino.")
            self.controllers["arduino"] = MagicMock()

    @property
    def is_running(self):
        return self._running

    def perform_spraycoat(self, parameters):
        print(f"Received parameters: {parameters}")
        return self.controllers["spraycoater"].perform_spraycoat(parameters)

    def initialize_parameters(self, **kwargs):
        print(f"Received parameters: {kwargs}")
        return self.controllers["spraycoater"].initialize_parameters(**kwargs)

    def get_status_update(self):
        return self.controllers["spraycoater"].get_status_update()
