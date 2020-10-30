import sys
import glob
import serial
import io

class HotPlateController():
    """
    Controller for the Torrey-Pines HP60 Scientific hot plate.
    Communicates with the hot plate over a serial connection, DB9 connector.
    """
    def __init__(self):
        self.hot_plate = None

    def __del__(self):
        if self.hot_plate:
            self.hot_plate.close()
            print("Closed hot plate connection.")

    def connect(self, port):
        """
        Attempt to establish a connection with the hot plate and check its serial number.
        If 'HP' is not in the serial number, we didn't connect to the correct device.
        """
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

    def close(self):
        """
        Safely close the serial communication port.
        """
        self.hot_plate.close()

    def send_command(self, cmd_str):
        """
        Send commands to the hot plate via serial communication.
        The hot plate uses carriage return ended lines, so carriage returns are
        appended to all sent commands.
        Returns the response message from the hot plate.
        """
        self.hot_plate.write(str.encode("{}\r".format(cmd_str)))
        #This will read until we encounter a "\r",
        #or when the serial timeout been reached.
        message = self.hot_plate.read_until(str.encode("\r"))
        return message.decode().strip()

    def get_serial_number(self):
        """ Query for the serial number, and return the response. """
        return self.send_command("v")

    def get_plate_temperature(self):
        """ Query for the plate temp, and return the response. """
        return self.send_command("a")

    def get_probe_temperature(self):
        """ Query for the probe temp, and return the response. """
        return self.send_command("b")

    def get_timer(self):
        """ Query for the timer value, format it, and return the formatted response. """
        time = self.send_command("c")
        # time = time.decode()
        groups = [time[i:i+2] for i in range(0, len(time), 2)]
        return ":".join(groups)

    def set_timer(self, time):
        """ Set a new timer value. """
        return self.send_command("C{}".format(time))

    def get_target_ramp(self):
        """ Query for the ramp setpoint, and return the response. """
        return self.send_command("d")

    def set_target_ramp(self, ramp):
        """ Set a new ramp setpoint. """
        message = self.send_command("D{}".format(ramp))
        return message

    def get_target_temperature(self):
        """ Query for the target temperature setpoint, and return the response. """
        return self.send_command("e")

    def set_target_temperature(self, temp):
        """ Set a new temperature setpoint. """
        message = self.send_command("E{}".format(temp))
        return message

    def get_temp_units(self):
        """ Query for the temperature unit, and return the response. """
        return self.send_command("h")

    def set_temp_units(self, unit):
        """ Set the new temperature unit. """
        return self.send_command("H{}".format(unit))

    def set_heater_off(self, arg=None):
        """
        Shortcut command for setting the hot plate setpoint to 0 and
        stopping the heating process.
        """
        return self.send_command("K")

    def set_auto_off(self, auto_off=True):
        """
        Whether the hot plate should shut off after timer countdown to 0.
        """
        if auto_off:
            state = 1
        else:
            state = 0
        return self.send_command("I{}".format(state))
