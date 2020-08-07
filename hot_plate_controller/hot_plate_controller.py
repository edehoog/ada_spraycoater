import sys
import glob
import serial
import io

class HotPlateController():
    def __init__(self):
        self.hot_plate = None
        # self.connect()

    def __del__(self):
        if self.hot_plate:
            self.hot_plate.close()

    def connect(self, port):
        # attempt to establish a connection.
        self.hot_plate = serial.Serial(port,
                                  baudrate=9600,
                                  bytesize=serial.EIGHTBITS,
                                  parity=serial.PARITY_NONE,
                                  stopbits=serial.STOPBITS_ONE,
                                  timeout=1,
                                  xonxoff=0,
                                  rtscts=0)
        sn = self.get_serial_number()
        if not "HP" in str(sn.strip()):
            raise ValueError("Unexpected serial number, using emulated hot plate.")

    # def connect(self, port):
    #     # attempt to establish a connection.
    #     self.hot_plate = serial.Serial('/dev/ttyUSB0',
    #                               baudrate=9600,
    #                               bytesize=serial.EIGHTBITS,
    #                               parity=serial.PARITY_NONE,
    #                               stopbits=serial.STOPBITS_ONE,
    #                               timeout=1,
    #                               xonxoff=0,
    #                               rtscts=0)
    #     sn = self.get_serial_number()
    #     if not "HP" in str(sn.strip()):
    #         raise ValueError("Unexpected serial number, using emulated hot plate.")

    def close(self):
        self.hot_plate.close()

    def send_command(self, cmd_str):
        self.hot_plate.write(str.encode("{}\r".format(cmd_str)))
        #This will read until we encounter a "\r",
        #or when the serial timeout been reached.
        message = self.hot_plate.read_until(str.encode("\r"))
        return message.decode().strip()

    def get_serial_number(self):
        return self.send_command("v")

    def get_plate_temperature(self):
        return self.send_command("a")

    def get_probe_temperature(self):
        return self.send_command("b")

    def get_timer(self):
        time = self.send_command("c")
        # time = time.decode()
        groups = [time[i:i+2] for i in range(0, len(time), 2)]
        return ":".join(groups)

    def set_timer(self, time):
        return self.send_command("C{}".format(time))

    def get_target_ramp(self):
        return self.send_command("d")

    def set_target_ramp(self, ramp):
        message = self.send_command("D{}".format(ramp))
        return message

    def get_target_temperature(self):
        return self.send_command("e")

    def set_target_temperature(self, temp):
        message = self.send_command("E{}".format(temp))
        return message

    def get_temp_units(self):
        return self.send_command("h")

    def set_temp_units(self, unit):
        return self.send_command("H{}".format(unit))

    def set_heater_off(self, arg=None):
        return self.send_command("K")
