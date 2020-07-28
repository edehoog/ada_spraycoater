import sys
import glob
import serial
import io

class HotPlateController():
    def __init__(self):
        self.hot_plate = None
        self.connect()

    def __del__(self):
        if self.hot_plate:
            self.hot_plate.close()

    def connect(self):
        # attempt to establish a connection.
        self.hot_plate = serial.Serial('/dev/ttyUSB0',
                                  baudrate=9600,
                                  bytesize=serial.EIGHTBITS,
                                  parity=serial.PARITY_NONE,
                                  stopbits=serial.STOPBITS_ONE,
                                  timeout=1,
                                  xonxoff=0,
                                  rtscts=0)
        #For messages received from this serial port, look for EOL character \r
        self.hot_plate_text = io.TextIOWrapper(hot_plate, newline='\r')

    def send_command(cmd_str):
        self.hot_plate.write(str.encode("{}\r".format(cmd_str)))
        self.hot_plate_text.flush()
        return self.hot_plate_text.readline()

    def get_serial_number(self):
        message = self.send_command("v")
        print(message)

    def get_plate_temperature(self):
        message = self.send_command("a")
        print(message)

    def get_probe_temperature(self):
        message = self.send_command("b")
        print(message)
