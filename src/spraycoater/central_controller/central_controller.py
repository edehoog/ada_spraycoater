# Python package imports
from ftdi_serial import Serial as FTDISerial

# Zaber imports
from zaber_motion.ascii import Connection
from zaber_motion.exceptions.connection_failed_exception import ConnectionFailedException

# Local imports
try:
    from src.spraycoater.motor_controller import MotorController, EmulatedMotorController
    from src.spraycoater.hot_plate_controller import HotPlateController, EmulatedHotPlateController
    from src.spraycoater.nidaq_controller import NIDAQController, EmulatedNIDAQController
    from src.spraycoater.arduino_controller import ArduinoController, EmulatedArduinoController
    from src.spraycoater.peristaltic_controller import PeristalticController, EmulatedPeristalticController
    from src.spraycoater.spraycoater_controller import SpraycoaterController
    try:
        from src.spraycoater.cavro_controller import CavroController
    except ImportError as e:
        print(e)
        print("Importing EmulatedCavroController instead.")
        from src.spraycoater.cavro_controller import EmulatedCavroController
except ModuleNotFoundError as e:
    from spraycoater.motor_controller import MotorController, EmulatedMotorController
    from spraycoater.hot_plate_controller import HotPlateController, EmulatedHotPlateController
    from spraycoater.nidaq_controller import NIDAQController, EmulatedNIDAQController
    from spraycoater.arduino_controller import ArduinoController, EmulatedArduinoController
    from spraycoater.peristaltic_controller import PeristalticController, EmulatedPeristalticController
    from spraycoater.spraycoater_controller import SpraycoaterController
    from spraycoater.cavro_controller import CavroController
    from spraycoater.cavro_controller import EmulatedCavroController

# # from src.spraycoater.motor_controller import MotorController, EmulatedMotorController
# # from src.spraycoater.hot_plate_controller import HotPlateController, EmulatedHotPlateController
# # from src.spraycoater.nidaq_controller import NIDAQController, EmulatedNIDAQController
# # from src.spraycoater.arduino_controller import ArduinoController, EmulatedArduinoController
# # from src.spraycoater.peristaltic_controller import PeristalticController, EmulatedPeristalticController
# # from src.spraycoater.spraycoater_controller import SpraycoaterController
#
# try:
#     from src.spraycoater.cavro_controller import CavroController
# except Exception as e:
#     print(e)
# from src.spraycoater.cavro_controller import EmulatedCavroController

class CentralController():
    """
    Main class for central control, based on the old GUIController, but
    without all the fuss for starting and maintaining an active GUI.
    """
    def __init__(self):
        self.controllers = {}
        self._running = True


    def init_all(self) -> None:
        self.init_motors()
        self.init_hot_plate()
        self.init_nidaq()
        self.init_arduino()
        self.init_peristaltic()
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
            self.controllers["cavro"] = EmulatedCavroController()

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
            return self.controllers["hot_plate"]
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
            # connection = Connection.open_serial_port("COM10")  # For spraycoater PC, anker hub #2
            # connection = Connection.open_serial_port("COM13")  # For spraycoater PC, anker hub #2
            connection = Connection.open_serial_port("COM5")  # Bismuth PC.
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
            # self.controllers["peristaltic"].connect("COM4")  # On AdaMEA PC with RS232 card.
            self.controllers["peristaltic"].connect("COM25252")  # Something non-existent.
            self.controllers["peristaltic"].setup_init()
        except Exception as e:
            print(e)
            print("No peristaltic detected, using EmulatedPeristalticController.")
            self.controllers["peristaltic"] = EmulatedPeristalticController()

    def init_arduino(self) -> None:
        """
        Start the arduino serial connection.
        If failed, use an emulated controller instead.
        """
        try:
            self.controllers["arduino"] = ArduinoController()
            self.controllers["arduino"].connect("COM4") # Bismuth PC.
            # self.controllers["arduino"].connect("COM9")
            # self.controllers["arduino"].connect("COM20")  # Spraycoater PC, anker HUB #4
            self.controllers["arduino"].setup_init()
            return self.controllers["arduino"]
        except Exception as e:
            print(e)
            print("No arduino detected.")
            self.controllers["arduino"] = EmulatedArduinoController()

    @property
    def is_running(self):
        return self._running

    def perform_spraycoat(self, parameters):
        print(f"Received parameters: {parameters}")
        return self.controllers["spraycoater"].perform_spraycoat(parameters)

    def initialize_parameters(self, **kwargs):
        print(f"Received parameters: {kwargs}")
        return self.controllers["spraycoater"].initialize_parameters(**kwargs)
