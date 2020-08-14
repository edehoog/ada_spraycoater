import serial
import time

relay_ports = [i for i in range(22, 31)]
relay_ports_map = {}
for i, port in enumerate(relay_ports):
    relay_ports_map[i] = port
state_map = {"High": "1", "Low": "0"}

class ArduinoController():
    def __init__(self):
        self.arduino = None

    def connect(self, port):
        # attempt to establish a connection.
        self.arduino = serial.Serial(port,
                                  baudrate=115200,
                                  bytesize=serial.EIGHTBITS,
                                  parity=serial.PARITY_NONE,
                                  stopbits=serial.STOPBITS_ONE,
                                  timeout=1,
                                  xonxoff=0,
                                  rtscts=0)
        self.arduino.write(str.encode("p\n"))
        #read until message is received to ensure that operation carries out properly.
        self.arduino.read_until(str.encode("\n"))

    def test(self):
        self.arduino.write(str.encode("p\n"))
        message = self.arduino.read_until(str.encode("\n"))
        print(message)
        self.arduino.write(str.encode("c23\n"))
        message = self.arduino.read_until(str.encode("\n"))
        print(message)
        self.arduino.write(str.encode("s23\n"))
        message = self.arduino.read_until(str.encode("\n"))
        print(message)

    def setup_init(self):
        """
        Sets all relays to HIGH for init, so that relays are off. (Active LOW)
        """
        int_states = ["1"]*8
        cmd_str = "m["+",".join(int_states)+"]" #m for multiple
        self.arduino.write(str.encode(cmd_str+"\n"))
        message = self.arduino.read_until(str.encode("\n"))
        # print(cmd_str)
        # for i in range(22, 31):
        #     self.arduino.write(str.encode("s{}\n".format(i)))
        #     message = self.arduino.read_until(str.encode("\n"))

    def set_high(self, id):
        self.arduino.write(str.encode("s{}\n".format(relay_ports_map[id])))
        message = self.arduino.read_until(str.encode("\n"))
        return message

    def set_low(self, id):
        self.arduino.write(str.encode("c{}\n".format(relay_ports_map[id])))
        message = self.arduino.read_until(str.encode("\n"))
        return message

    def set_all(self, states):
        """
        Set all relays according to the given list of states.
        """
        int_states = [state_map[s] for s in states]
        cmd_str = "m["+",".join(int_states)+"]" #m for multiple
        self.arduino.write(str.encode(cmd_str+"\n"))
        message = self.arduino.read_until(str.encode("\n"))
        print(cmd_str)
        return message