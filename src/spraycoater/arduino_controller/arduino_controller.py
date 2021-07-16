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
    def __init__(self, com_port="COM4"):
        """
        Constructor for the ArduinoController. Doesn't need to do too much.
        """
        self.arduino = None
        self.lock = threading.Lock()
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
        message = self._send_message_get_response(str.encode("PING\n"))
        logger.info(message)
        # self.arduino.write(str.encode("p\n"))
        #read until message is received to ensure that operation carries out properly.
        # self.arduino.read_until(str.encode("\n"))

    def setup_init(self):
        """
        Sets all relays to HIGH for initialization, so that relays are off. (Active LOW)
        """
        int_states = ["1"]*8
        cmd_str = "MULTISET ["+",".join(int_states)+"]" #m for multiple
        message = self._send_message_get_response(str.encode(cmd_str+"\n"))
        # self.arduino.write(str.encode(cmd_str+"\n"))
        # message = self.arduino.read_until(str.encode("\n"))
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

    def _send_message_get_response(self, message=str.encode(""), delay=0.005):
        logger.info(message)
        self.clear_buffers()
        self.arduino.write(message)
        time.sleep(delay)
        message = self.arduino.read_until(str.encode("\n"))
        return message

    def set_high(self, id):
        """
        Sets a relay to high.
        Parameters:
            id - The ID of the relay, from 0~7 inclusive. Will be mapped to the output pins via relay_ports_map
        """
        with self.lock:
            message = self._send_message_get_response(str.encode(f"SET {arduino_relay_ports_map[id]}\n"))
            # self.arduino.write(str.encode(f"SET {arduino_relay_ports_map[id]}\n"))
            # message = self.arduino.read_until(str.encode("\n"))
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
        with self.lock:
            message = self._send_message_get_response(str.encode(f"CLEAR {arduino_relay_ports_map[id]}\n"))
            # self.arduino.write(str.encode(f"CLEAR {arduino_relay_ports_map[id]}\n"))
            # message = self.arduino.read_until(str.encode("\n"))
            return message

    def set_pin_low(self, pin):
        """
        Sets a relay to low.
        Parameters:
            pin - pin number to set low.
        """
        with self.lock:
            message = self._send_message_get_response(str.encode(f"CLEAR {pin}\n"))
            # self.arduino.write(str.encode(f"CLEAR {pin}\n"))
            # message = self.arduino.read_until(str.encode("\n"))
            return message

    def set_pin_high(self, pin):
        """
        Sets a relay to low.
        Parameters:
            pin - pin number to set high.
        """
        with self.lock:
            message = self._send_message_get_response(str.encode(f"SET {pin}\n"))
            # self.arduino.write(str.encode(f"SET {pin}\n"))
            # message = self.arduino.read_until(str.encode("\n"))
            return message


    def set_all(self, relay_states, pwm_states):
        """
        Set all relays according to the given list of states.
        Uses the m command as implemented in serial_read_response.ino
        Parameters:
            states - a list of states, eg. ['High, 'Low', 'High', ... ]
        """
        with self.lock:
            int_states = [arduino_state_map[s] for s in relay_states]
            cmd_str = f"MULTISET [{','.join(int_states)}]" #m for multiple
            message = self._send_message_get_response(str.encode(cmd_str+"\n"))
            # self.arduino.write(str.encode(cmd_str+"\n"))
            # message = self.arduino.read_until(str.encode("\n"))
        for i, pwm in enumerate(pwm_states):
            self.set_pwm(i, pwm)
        return message

    def set_pwm(self, id, pwm_val):
        """
        Set PWM value to PWM pin.
        """
        with self.lock:
            pin_num = arduino_pwm_id_to_pin[id]
            message = self._send_message_get_response(str.encode(f"PWM {pin_num},{int(pwm_val)}\n"))
            # self.arduino.write(str.encode(f"PWM {pin_num},{int(pwm_val)}\n"))
            # message = self.arduino.read_until(str.encode("\n"))
            return message

    def read_digital(self, pin):
        with self.lock:
            message = self._send_message_get_response(str.encode(f"READ {pin}\n"))
            # self.arduino.write(str.encode(f"READ {pin}\n"))
            # message = self.arduino.read_until(str.encode("\n"))
            return message

    @retry(tries=5, delay=3, logger=logger)
    def read_generator_error(self, retries=5):
        with self.lock:
            for i in range(retries):
                generator_error_pin = arduino_digital_device_to_pin["generator_error"]
                message = self._send_message_get_response(str.encode(f"READ {generator_error_pin}\n"))
                # self.arduino.write(str.encode(f"READ {generator_error_pin}\n"))
                # message = self.arduino.read_until(str.encode("\n"))
                #
                # message = self.read_digital(pin=generator_error_pin)
                if "1" in message.decode():
                    logger.info("Error detected on spray.")
                    return True
            return False

    @retry(tries=5, delay=3, logger=logger)
    def read_light_curtain(self, samples=5):
        with self.lock:
            sample_list = []
            for i in range(samples):
                light_curtain_pin = arduino_digital_device_to_pin["light_curtain"]
                message = self._send_message_get_response(str.encode(f"READ {light_curtain_pin}\n"))
                # self.clear_buffers()
                # self.arduino.write(str.encode(f"READ {light_curtain_pin}\n"))
                # message = self.arduino.read_until(str.encode("\n"))
                # message = self.read_digital(pin=light_curtain_pin)
                sample_list.append(int(message))
            if sum(sample_list) > samples/2.0:
                # More 1's than 0's.
                return True
            else:
                # More 0's than 1's.
                return False

    def set_leds(self, R, G, B, W):
        with self.lock:
            message = self._send_message_get_response(str.encode(f"LED[{R},{G},{B},{W}]\n"))
            # self.clear_buffers()
            # self.arduino.write(str.encode(f"LED[{R},{G},{B},{W}]\n"))
            # message = self.arduino.read_until(str.encode("\n"))
