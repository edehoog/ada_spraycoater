try:
    from src.spraycoater.tools.dicts_lists import arduino_pwm_id_to_pin
except ModuleNotFoundError as e:
    from spraycoater.tools.dicts_lists import arduino_pwm_id_to_pin
from unittest.mock import MagicMock
import logging

logger = logging.getLogger(__name__)

relay_ports = [i for i in range(22, 31)]
relay_ports_map = {}
for i, port in enumerate(relay_ports):
    relay_ports_map[i] = port
state_map = {"High": "1", "Low": "0"}

class EmulatedArduinoController(MagicMock):
    def __init__(self, *args, **kwargs):
        super().__init__()
        pass

    def set_high(self, id):
        message = "Setting relay {} to HIGH.".format(id)
        print(message)
        return message

    def set_low(self, id):
        message = "Setting relay {} to LOW.".format(id)
        print(message)
        return message

    def set_all(self, relay_states, pwm_states):
        """
        Set all relays according to the given list of states.
        """
        int_states = [state_map[s] for s in relay_states]
        print("Setting relays to: [" + ",".join(int_states) + "].")
        print(f"Setting pwms to: {pwm_states}")

    def set_pwm(self, id, pwm_val):
        """
        Set PWM value to PWM pin.
        """
        pin_num = arduino_pwm_id_to_pin[id]
        cmd_str = str.encode("d{},{}\n".format(pin_num, int(pwm_val)))
        # logger.info(f"Arduino cmd string: {cmd_str}")
