import serial
import time

class PeristalticController():
    def __init__(self):
        self.settings = {}
        self.settings["channel_addressing"] = False
        mode = {}
        clockwise = {}
        status = {}
        for i in range(1,5):
            mode[i] = "rpm"
            clockwise[i] = True
            status[i] = False
        self.settings["mode"] = mode
        self.settings["clockwise"] = clockwise

    def __del__(self):
        if self.connection:
            self.connection.close()

    def connect(self, port):
        # attempt to establish a connection.
        self.connection = serial.Serial(port,
                                  baudrate=9600,
                                  bytesize=serial.EIGHTBITS,
                                  parity=serial.PARITY_NONE,
                                  stopbits=serial.STOPBITS_ONE,
                                  timeout=1,
                                  xonxoff=0,
                                  rtscts=0)
        sn = self.get_serial_number()
        if not "D20000709" in sn.strip():
            raise ValueError("Unexpected serial number, using emulated peristaltic pump.")

    def send_command(self, cmd_str, response_type="status"):
        self.connection.write(str.encode(cmd_str+"\r"))
        if response_type == "status":
            # Read one byte, single character with no carriage return or newline.
            message = self.connection.read()
        else:
            message = self.connection.read_until(str.encode("\n"))
        return message.decode()

    def setup_init(self):
        self.send_command("@1") # Set the only pump we have as Pump 1.
        self.set_channel_addressing(False) # Set to batch channel addressing
        self.stop_all() # Halt all channels.


        self.set_channel_addressing(True)
        self.start_all()
        self.set_channel_clockwise(channel=1, clockwise=False)

    def set_channel_clockwise(self, channel=1, clockwise=True):
        """ Set the specified channel to cw motion if clockwise is True, ccw otherwise. """
        self.settings["clockwise"] = clockwise
        if clockwise:
            message = self.send_command("{}J".format(channel))
        else:
            message = self.send_command("{}K".format(channel))
        return message

    def set_channel_mode(self, channel=1, mode="rpm"):
        self.settings["mode"][channel] = mode
        if mode == "rpm":
            message = self.send_command("{}L".format(channel))
        elif mode == "flow_rate":
            message = self.send_command("{}M".format(channel))
        elif mode == "volume_at_rate":
            message = self.send_command("{}O".format(channel))
        elif mode == "volume_over_time":
            message = self.send_command("{}G".format(channel))
        elif mode == "volume_pause":
            message = self.send_command("{}Q".format(channel))
        elif mode == "time":
            message = self.send_command("{}N".format(channel))
        elif mode == "time_pause":
            message = self.send_command("{}P".format(channel))
        return message

    def set_channel_addressing(self, individual=False):
        """ Set individual channel control. True for individual control, False for batch."""
        message = self.send_command("1~{}".format(int(individual)), response_type="data")
        self.settings["channel_addressing"] = individual
        return message

    def get_channel_addressing(self):
        message = self.send_command("1~", response_type="data")
        return int(message)

    def get_serial_number(self):
        message = self.send_command("1xS", response_type="data")
        return message

    def stop(self, channel=1):
        self.settings["status"][channel] = False
        message = self.send_command("{}I".format(channel))
        return message

    def stop_all(self):
        address_mode = self.settings["channel_addressing"] # Save the previous addressing mode.
        self.set_channel_addressing(False)
        self.stop(channel=1)
        if address_mode:
            self.set_channel_addressing(bool(address_mode)) # Reset the previous addressing mode.

    def start(self, channel=1):
        self.settings["status"][channel] = True
        message = self.send_command("{}H".format(channel))
        return message

    def start_all(self):
        address_mode = self.settings["channel_addressing"] # Save the previous addressing mode.
        self.set_channel_addressing(False)
        self.start(channel=1)
        if address_mode:
            self.set_channel_addressing(bool(address_mode)) # Reset the previous addressing mode.
