import serial
import time

relay_ports = [i for i in range(22, 31)]
relay_ports_map = {}
for i, port in enumerate(relay_ports):
    relay_ports_map[i] = port
state_map = {"High": "1", "Low": "0"}

class EmulatedArduinoController():
    def __init__(self):
        pass

    def set_high(self, id):
        message = "Setting relay {} to HIGH.".format(id)
        print(message)
        return message

    def set_low(self, id):
        message = "Setting relay {} to LOW.".format(id)
        print(message)
        return message

    def set_all(self, states):
        """
        Set all relays according to the given list of states.
        """
        int_states = [state_map[s] for s in states]
        print("Setting relays to: [" + ",".join(int_states) + "].")
