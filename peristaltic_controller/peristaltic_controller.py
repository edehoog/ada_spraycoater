import serial
import time
from decimal import Decimal

from gui.tools.dicts_lists import reglo_icc_mode_map, \
                                  reglo_icc_volume_to_ml_conversion_map


def fexp(number):
    """
    Returns the exponent of a number, base 10.
    """
    (sign, digits, exponent) = Decimal(number).as_tuple()
    return len(digits) + exponent - 1

def fman(number):
    """
    Returns the mantissa of a number, base 10.
    """
    return Decimal(number).scaleb(-fexp(number)).normalize()

class PeristalticController():
    def __init__(self):
        self.settings = {}
        self.settings["num_channels"] = 4
        self.settings["channel_addressing"] = False
        mode = {}
        direction = {}
        moving = {}
        rpm = {}
        mode = {}
        volume = {}
        time = {}
        for i in range(1, self.settings["num_channels"]+1):
            mode[i] = "rpm"
            direction[i] = "cw"
            moving[i] = False
            rpm[i] = 0.1
            mode[i] = "RPM"
        self.settings["mode"] = mode
        self.settings["direction"] = direction
        self.settings["moving"] = moving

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

    def send_command(self, cmd_str, **kwargs):
        """
        Send a general command.
        Arguments include the response type (one byte or many bytes) and whether to gather a response for this at all.
        """
        self.connection.write(str.encode(cmd_str+"\r")) # Send the command to the pump.
        get_response = kwargs.get("get_response", True)
        if get_response:
            response_type = kwargs.get("response_type", "status")
            # Make sure we only read the most recent response.
            self.connection.reset_input_buffer()
            if response_type == "status":
                # Read one byte, single character with no carriage return or newline.
                message = self.connection.read()
            else:
                # All other responses are terminated by a \r\n, so we read until a \n.
                message = self.connection.read_until(str.encode("\n"))
            return message.decode()
        else:
            return

    def setup_init(self):
        self.send_command("@1") # Set the only pump we have as Pump 1.
        self.set_channel_addressing(True) # Set to all channel addressing. It's worth it to iterate over
        self.stop_all() # Halt all channels.
        for i in range(1,self.settings["num_channels"]+1): # Set initial directions to clockwise.
            self.set_channel_direction(channel=i, clockwise=True)
        print("Inital settings: {}".format(self.settings))

    def test(self):
        for i in range(1,self.settings["num_channels"]+1):
            self.set_rpm(channel=i, rpm=i)
            self.start(channel=i)
        time.sleep(2)
        for i in range(1,self.settings["num_channels"]+1):
            self.set_channel_direction(channel=i, clockwise=False)
            self.set_rpm(channel=i, rpm=i*20)
        time.sleep(2)
        self.stop_all()

    def set_channel_direction(self, channel=1, clockwise=True, **kwargs):
        """ Set the specified channel to cw motion if clockwise is True, ccw otherwise. """
        if clockwise:
            self.settings["direction"] = "cw"
            message = self.send_command("{}J".format(channel), **kwargs)
        else:
            self.settings["direction"] = "ccw"
            message = self.send_command("{}K".format(channel), **kwargs)
        return message

    def set_channel_mode(self, channel=1, mode="RPM", **kwargs):
        self.settings["mode"][channel] = mode
        message = self.send_command("{}{}".format(channel, reglo_icc_mode_map[mode]), **kwargs)
        return message

    def set_channel_addressing(self, individual=False, **kwargs):
        """
        Set individual channel control.
        True for individual control, False for batch.
        Try not to call this too many times, takes up to 1 second on the AdaMEA PC.
        """
        message = self.send_command("1~{}".format(int(individual)), **kwargs)
        self.settings["channel_addressing"] = individual
        return message

    def get_channel_addressing(self, **kwargs):
        message = self.send_command("1~", response_type="data", **kwargs)
        return int(message)

    def get_serial_number(self, **kwargs):
        message = self.send_command("1xS", response_type="data", **kwargs)
        return message

    def stop(self, channel=1, **kwargs):
        self.settings["moving"][channel] = False
        message = self.send_command("{}I".format(channel), **kwargs)
        return message

    def stop_all(self, **kwargs):
        for i in range(1,self.settings["num_channels"]+1):
            self.stop(channel=i, **kwargs)

    def start(self, channel=1, **kwargs):
        self.settings["moving"][channel] = True
        message = self.send_command("{}H".format(channel), **kwargs)
        return message

    def start_all(self, **kwargs):
        for i in range(1,self.settings["num_channels"]+1):
            self.start(channel=i, **kwargs)

    def set_channel_rpm(self, channel=1, rpm=0.1, **kwargs):
        """
        Sets the RPM of the selected channel.
        Note that the Reglo ICC will only accept RPMs between 0.1 and 100 RPM.
        Therefore, we will bound the RPM settings within this range.
        """
        rpm = min(100, max(rpm, 0.1)) # At this point rpm is bounded between 0.1 and 100.
        rpm_str = str(int(rpm*100)).zfill(6) #Now, format it in units of cRPM (centi-revolutions-per-minute) and width 6.
        message = self.send_command("{}S{}".format(channel, rpm_str))
        self.settings["rpm"] = rpm
        return message

    def set_channel_volume(self, channel=1, volume=1, unit="mL"):
        #convert volume to mL
        volume_ml = volume * reglo_icc_volume_to_ml_conversion_map[unit]
        #get mantissa and strip decimal place.
        volume_man_str = str(fman(volume_ml)).replace(".", "")
        #take only the first 4 digits of mantissa, fill with 0 if not long enough.
        volume_man_str = volume_man_str[0:4].ljust(4, "0")
        volume_exp_str = str(abs(fexp(volume_ml)))
        if fexp(volume_ml) >= 0:
            volume_exp_sign = "+"
        else:
            volume_exp_sign = "-"
        print(volume_man_str, volume_exp_sign, volume_exp_str)
        message = self.send_command("{}v{}{}{}".format(channel, volume_man_str, volume_exp_sign, volume_exp_str), response_type="data")
        return message
