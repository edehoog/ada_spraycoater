import serial
import time
try:
    from src.spraycoater.tools.dicts_lists import arduino_relay_ports, \
                                  arduino_relay_ports_map, \
                                  arduino_state_map, \
                                  arduino_pwm_id_to_pin,\
                                  arduino_digital_device_to_pin
except ModuleNotFoundError as e:
    from spraycoater.tools.dicts_lists import arduino_relay_ports, \
                                  arduino_relay_ports_map, \
                                  arduino_state_map, \
                                  arduino_pwm_id_to_pin, \
                                  arduino_digital_device_to_pin
import logging
import threading
from retry import retry

logger = logging.getLogger(__name__)

class ArduinoController():
    """
    Controller for the Arduino DUE. Mainly used to actuate solenoids via relays connected to digital outputs.
    May be extended in the future to accommodate more pins, functions, etc.
    Controls Arduino via serial communication.
    """
    COM_PORT="COM4"
    def __init__(self, com_port="COM7"):
        """
        Constructor for the ArduinoController. Doesn't need to do too much.
        """
        self.COM_PORT = com_port
        self.arduino = None
        # self.lock = threading.Lock()
        self.lock = threading.RLock() # Re-entrant lock so that the same thread can get the same lock multiple times
        logger.debug("Setting up Arduino...")
        self.connect(com_port)
        self.setup_init()

    def __del__(self):
        """
        Destructor for the Arduino connection.
        """
        if self.arduino:
            self.arduino.close()
            logger.debug("Arduino connection closed.")

    def connect(self, port):
        """
        Attempt to establish a connection to the provided serial port.

        Parameters:
            port - Name of serial port to connect to.
        """
        logger.debug("Connecting to Arduino over serial.")
        self.arduino = serial.Serial(port,
                                  baudrate=115200,
                                  bytesize=serial.EIGHTBITS,
                                  parity=serial.PARITY_NONE,
                                  stopbits=serial.STOPBITS_ONE,
                                  timeout=1,
                                  xonxoff=0,
                                  rtscts=0)
        time.sleep(1)
        message = self._send_message_get_response("PING\n")
        logger.info(message)

    def disconnect(self):
        self.arduino.close()
        self.arduino = None

    def reset_serial_connection(self):
        with self.lock:
            logger.info(f"Resetting Arduino serial communication on {self.COM_PORT}")
            self.disconnect()
            self.connect(self.COM_PORT)

    def setup_init(self):
        """
        Sets all relays to HIGH for initialization, so that relays are off. (Active LOW)
        """
        int_states = ["1"]*8
        cmd_str = "MULTISET ["+",".join(int_states)+"]" #m for multiple
        message = self._send_message_get_response(cmd_str+"\n")
        self.set_leds(100,0,0,0)
        time.sleep(0.5)
        self.set_leds(0,100,0,0)
        time.sleep(0.5)
        self.set_leds(0,0,100,0)
        time.sleep(0.5)
        self.set_leds(0,0,0,100)
        time.sleep(0.5)
        self.set_leds(0,0,0,0)
        time.sleep(0.5)
        logger.info("Arduino setup complete.")

    def wait_for_serial_connection(self):
        """If a serial connection doesn't exist, block until one exists."""
        while self.arduino is None:
            time.sleep(1)
            logger.info("No serial connection available, a process is being blocked.")


    @retry(tries=20, delay=2, logger=logger)
    def _send_message_get_response(self, message="", delay=0.01):
        # self.wait_for_serial_connection()
        with self.lock:
            message = str.encode(message)
            logger.debug(f"Arduino message sent (encoded):\t\t {message}")
            self.clear_buffers()
            self.arduino.write(message)
            time.sleep(delay)
            message = self.arduino.read_until(str.encode("\n"))
            logger.debug(f"Arduino message received (encoded):\t {message}")
            message = message.decode("utf-8")
            if message == "":
                self.reset_serial_connection()
                raise ValueError(f"Received {message} from Arduino, Arduino has been reset.")
            return message

    def set_high(self, id):
        """
        Sets a relay to high.
        Parameters:
            id - The ID of the relay, from 0~7 inclusive. Will be mapped to the output pins via relay_ports_map
        """
        message = self._send_message_get_response(f"SET {arduino_relay_ports_map[id]}\n")
        return message

    def clear_buffers(self):
        self.arduino.reset_input_buffer()
        self.arduino.reset_output_buffer()

    def set_low(self, id):
        """
        Sets a relay to low.
        Parameters:
            id - The ID of the relay, from 0~7 inclusive. Will be mapped to the output pins via relay_ports_map
        """
        message = self._send_message_get_response(f"CLEAR {arduino_relay_ports_map[id]}\n")
        return message

    def set_pin_low(self, pin):
        """
        Sets a relay to low.
        Parameters:
            pin - pin number to set low.
        """
        message = self._send_message_get_response(f"CLEAR {pin}\n")
        return message

    def set_pin_high(self, pin):
        """
        Sets a relay to low.
        Parameters:
            pin - pin number to set high.
        """
        message = self._send_message_get_response(f"SET {pin}\n")
        return message


    def set_all(self, relay_states, pwm_states):
        """
        Set all relays according to the given list of states.
        Uses the m command as implemented in serial_read_response.ino
        Parameters:
            states - a list of states, eg. ['High, 'Low', 'High', ... ]
        """
        int_states = [arduino_state_map[s] for s in relay_states]
        cmd_str = f"MULTISET [{','.join(int_states)}]" #m for multiple
        message = self._send_message_get_response(cmd_str+"\n")
        for i, pwm in enumerate(pwm_states):
            self.set_pwm(i, pwm)
        return message

    def set_pwm(self, id, pwm_val):
        """
        Set PWM value to PWM pin.
        """
        pin_num = arduino_pwm_id_to_pin[id]
        message = self._send_message_get_response(f"PWM {pin_num},{int(pwm_val)}\n")
        return message

    def read_digital(self, pin):
        message = self._send_message_get_response(f"READ {pin}\n")
        return message

    def read_generator_error(self):
        generator_error_pin = arduino_digital_device_to_pin["generator_error"]
        message = self._send_message_get_response(f"READ {generator_error_pin}\n")
        if "1" in message.decode():
            logger.info("Error detected on spray.")
            return True
        return False

    def read_light_curtain(self, samples=5):
        sample_list = []
        for i in range(samples):
            light_curtain_pin = arduino_digital_device_to_pin["light_curtain"]
            message = self._send_message_get_response(f"READ {light_curtain_pin}\n")
            sample_list.append(int(message))
        if sum(sample_list) > samples/2.0:
            # More 1's than 0's.
            return True
        else:
            # More 0's than 1's.
            return False

    def set_leds(self, R, G, B, W):
        message = self._send_message_get_response(f"LED[{R},{G},{B},{W}]\n")
