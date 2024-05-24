run_from_package = False

# Python package imports
from ftdi_serial import Serial as FTDISerial

# Zaber imports
from zaber_motion.ascii import Connection
from zaber_motion.exceptions.connection_failed_exception import ConnectionFailedException

# Local imports
try:
    from src.spraycoater.motor_controller import MotorController, EmulatedMotorController
    from src.spraycoater.nidaq_controller import NIDAQController, NIDAQJITController, EmulatedNIDAQController
    from src.spraycoater.arduino_controller import ArduinoController, EmulatedArduinoController
    from src.spraycoater.spraycoater_controller import SpraycoaterController
    try:
        from src.spraycoater.cavro_controller import CavroController
    except ImportError as e:
        print(e)
except ModuleNotFoundError as e:
    run_from_package = True
    from spraycoater.motor_controller import MotorController, EmulatedMotorController
    from spraycoater.nidaq_controller import NIDAQController, NIDAQJITController, EmulatedNIDAQController
    from spraycoater.arduino_controller import ArduinoController, EmulatedArduinoController
    from spraycoater.spraycoater_controller import SpraycoaterController
    from spraycoater.cavro_controller import CavroController

try:
    from ada_tools.obs_video import ObsVideo
except Exception as e:
    print(e)
from unittest.mock import MagicMock
import logging
import os
import sys
import time
import coloredlogs

# filename = os.path.join("saved_data", "logs", time.strftime("%Y%m%d_%H%M%S") +".txt")
# logging.basicConfig(filename=filename, level=logging.INFO, format='%(asctime)s::%(levelname)s::%(message)s')


logger = logging.getLogger(__name__)

LOG_LEVEL = "INFO"
# LOG_LEVEL = "DEBUG"

class Spraycoater():
    """
    Main class for central control, based on the old GUIController, but
    without all the fuss for starting and maintaining an active GUI.
    """
    def __init__(self):
        self._start_time = time.time()
        self._start_timestamp = time.strftime("%Y%m%d_%H%M%S")
        self.controllers = {}
        self._running = True
        self.create_save_dir()
        self.init_logging()
        # self.start_time = time.time()

    def create_save_dir(self):
        dir_path = os.path.join("D:"+os.sep, "spraycoater_data")
        # If this doesn't exist, we are NOT on Bismuth
        if not os.path.exists(dir_path):
            dir_path = os.path.join("saved_data", self._start_timestamp)
            # If this doesn't exist, create it.
            if not os.path.exists(dir_path):
                os.makedirs(dir_path, exist_ok=True)
        else:
            dir_path = os.path.join(dir_path, "saved_data", self._start_timestamp)
            if not os.path.exists(dir_path):
                os.makedirs(dir_path, exist_ok=True)


        self.save_data_path = dir_path

    def init_logging(self):
        # dir_path = os.path.join(self.save_data_path)
        # # dir_path = "logs"
        # if not os.path.exists(dir_path):
        #     os.makedirs(dir_path, exist_ok=True)
        # path = os.path.join(dir_path, self._start_timestamp+".txt")

        filename = os.path.join(self.save_data_path, "spraycoater.log")
        logger.info(f"Saving log to: {filename}")

        logging.basicConfig(filename=filename, level=logging.INFO, format='%(asctime)s::%(levelname)s::%(message)s', force=True)

        stdout_handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter('%(asctime)s::%(levelname)s::%(message)s', '%Y-%m-%d %H:%M:%S')
        stdout_handler.setFormatter(formatter)
        logger.addHandler(stdout_handler)
        coloredlogs.install(level=LOG_LEVEL)

    def init_all(self) -> None:
        self.init_motors()
        self.init_nidaq()
        self.init_arduino()
        self.init_cavro()
        self.init_spraycoater()

    def init_obs(self, streaming=True, recording=True):
        try:
            obs = ObsVideo(streaming=streaming, recording=recording)
            if obs.initialize_success:
                logger.info("OBS successfully initialized.")
                self.controllers["obs"] = obs
            else:
                self.controllers["obs"] = MagicMock()
        except Exception as e:
            logger.info(e)
            logger.info("OBS could not be instantiated, using Emulated OBS.")
            self.check_for_emulation(e=e, controller_description="obs")
            self.controllers["obs"] = MagicMock()

    def init_spraycoater(self) -> None:
        """
        Start the spraycoater_controller, a container that has access to all other instantiated controllers.
            ...including itself. Be careful here!
        """
        # SpraycoaterController doesn't do any connecting so it shouldn't fail.
        # No need for try/except
        self.controllers["spraycoater"] = SpraycoaterController(parent=self, controllers=self.controllers, save_file_path=self.save_data_path)

    def init_cavro(self) -> None:
        """
        Start the connection to the Cavro pump(s). If no connection is created, do not create a CavroController.
        """
        try:
            s = FTDISerial(baudrate=9600)
            self.controllers["cavro"] = CavroController(s)
        except Exception as e:
            logger.info(e)
            logger.info("No Cavro detected, emulating Cavro...")
            self.check_for_emulation(e=e, controller_description="cavro")
            self.controllers["cavro"] = MagicMock()
            logger.info("Cavro emulated.")

    def init_nidaq(self) -> None:
        """
        Start the connection to the NIDAQ module. If no module is detected,
        use an emulated module.
        """
        try:
            # self.controllers["nidaq"] = NIDAQController(save_file_path=self.save_data_path)
            self.controllers["nidaq"] = NIDAQJITController(save_file_path=self.save_data_path, start_time=self._start_time)
        except Exception as e:
            logger.info(e)
            logger.info("No NIDAQ detected, emulating NIDAQ...")
            self.check_for_emulation(e=e, controller_description="nidaq")
            self.controllers["nidaq"] = EmulatedNIDAQController()
            logger.info("NIDAQ emulated.")

    def check_for_emulation(self, e, controller_description):
        if run_from_package:
            logger.info(f"Do you want to emulate the {controller_description} controller? y/n")
            input_res = input()
            # print(input_res != "Y" and input_res != "y")
            if input_res != "Y" and input_res != "y":
                logger.info(f"No {controller_description} emulated, please try instantiating again.")
                raise e


    def init_motors(self) -> None:
        """
        Start the Zaber connection, and initialise the motor controller.
        If no stages are connected, initialise an emulated motor controller.
        """
        try:
            connection = Connection.open_serial_port("COM6")  # Bismuth PC.
            self.controllers["motors"] = MotorController(connection)
        except ConnectionFailedException as e:
            logger.info(e)
            logger.info("No motors detected, emulating motors...")
            self.check_for_emulation(e=e, controller_description="motor")
            self.controllers["motors"] = EmulatedMotorController(num_devices=1, num_axes=5)
            logger.info("Motors emulated.")

    def init_arduino(self) -> None:
        """
        Start the arduino serial connection.
        If failed, use an emulated controller instead.
        """
        try:
            self.controllers["arduino"] = ArduinoController()
            return self.controllers["arduino"]
        except Exception as e:
            logger.info(e)
            logger.info("No arduino detected, emulating Arduino...")
            self.check_for_emulation(e=e, controller_description="arduino")
            self.controllers["arduino"] = EmulatedArduinoController()
            logger.info("Arduino emulated.")

    @property
    def is_running(self):
        return self._running

    """
    The following are methods exposed for TCPIP client use:
    """

    def wait_for_temp(self, desired_temp=50, temp_eps=5, timeout=7200, polling_period=4):
        return self.controllers["spraycoater"]._wait_for_temp(desired_temp, temp_eps, timeout, polling_period)

    def perform_spraycoat(self, parameters):
        logger.info(f"Received parameters: {parameters}")
        return self.controllers["spraycoater"].perform_spraycoat(parameters)

    def initialize_parameters(self, **kwargs):
        logger.info(f"Received parameters: {kwargs}")
        self.init_obs(streaming=kwargs.get('stream_video', True), recording=kwargs.get('record_video', True))
        self.controllers["spraycoater"].obs = self.controllers["obs"]
        return self.controllers["spraycoater"].initialize_parameters(**kwargs)

    def prepare_spraycoat(self, parameters):
        logger.info(f"Received parameters: {parameters}")
        self.controllers["arduino"].reset_serial_connection()
        return self.controllers["spraycoater"].prepare_spraycoat(parameters)

    def transfer_vial(self, to_external_station=False, delay=10, press_enter_to_transfer=False):
        if to_external_station:
            logger.info(f"Moving vial holder outside")
        else:
            logger.info(f"Moving vial holder inside")
        return self.controllers["spraycoater"].transfer_vial(to_external_station=to_external_station, delay=delay, press_enter_to_transfer=press_enter_to_transfer)

    def get_status_update(self):
        return self.controllers["spraycoater"]._get_status_update()

    def add_to_preheat_queue(self, temp=None):
        return self.controllers["spraycoater"].add_to_preheat_queue(temp)

    def start_recording(self, recording_folder=None, max_recording_time=7200, retries=1, retry_delay=1):
        self.controllers["obs"].start_recording(recording_folder=recording_folder, max_recording_time=max_recording_time, retries=retries, retry_delay=retry_delay)

    def stop_recording(self):
        self.controllers["obs"].stop_recording()

    def start_streaming(self):
        self.controllers["obs"].start_streaming()

    def stop_streaming(self):
        self.controllers["obs"].stop_streaming()

    def preheat(self, target_temp, temp_eps, ramp):
        """
        Starts preheating the hot plate.
        Args:
            target_temp:
            temp_eps:

        Returns:

        """
        return self.controllers["spraycoater"].preheat(target_temp=target_temp, temp_eps=temp_eps, ramp=ramp)
