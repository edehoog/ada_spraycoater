import serial
import time
from decimal import Decimal

try:
    from src.spraycoater.tools.dicts_lists import reglo_icc_mode_map, \
                                      reglo_icc_volume_to_ml_conversion_map, \
                                      reglo_icc_time_to_seconds_conversion_map
except ModuleNotFoundError as e:
    from spraycoater.tools.dicts_lists import reglo_icc_mode_map, \
                                      reglo_icc_volume_to_ml_conversion_map, \
                                      reglo_icc_time_to_seconds_conversion_map

# from src.spraycoater.tools.dicts_lists import reglo_icc_mode_map, \
#                                   reglo_icc_volume_to_ml_conversion_map, \
#                                   reglo_icc_time_to_seconds_conversion_map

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

    connection = None

    def __init__(self):
        """
        Constructor for the Reglo ICC peristaltic pump.
        """
        self.settings = {}
        self.settings["num_channels"] = 4
        self.settings["channel_addressing"] = False
        direction = {}
        rpm = {}
        mode = {}
        volume = {}
        time = {}
        pause = {}
        cycles = {}
        for i in range(1, self.settings["num_channels"]+1):
            direction[i] = "Clockwise"
            rpm[i] = 0.1
            mode[i] = "RPM"
            time[i] = 1 # seconds
            volume[i] = 1 # mL
            pause[i] = 1 #seconds
            cycles[i] = 1
        self.settings["mode"] = mode
        self.settings["direction"] = direction
        self.settings["rpm"] = rpm
        self.settings["volume"] = volume
        self.settings["time"] = time
        self.settings["pause"] = pause
        self.settings["cycles"] = cycles

    def __del__(self):
        """
        Destructor for the peristaltic pump.
        """
        if self.connection:
            self.connection.close()
            print("Peristaltic connection closed.")

    def connect(self, port):
        """ Attempts to establish a connection with the Reglo ICC pump, and check its serial number. """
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
            raise ValueError("Unexpected serial number.")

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
        """
        Initial setup, only has to be run on power on.
        """
        self.send_command("@1") # Set the only pump we have as Pump 1.
        self.set_channel_addressing(True) # Set to individual channel addressing.
        self.stop_all() # Halt all channels.
        for i in range(1,self.settings["num_channels"]+1): # Set initial directions to clockwise.
            self.set_channel_direction(channel=i, clockwise=True)
        print("Inital settings: {}".format(self.settings))

    def test(self):
        """
        Test sequence.
        First, set channels to different RPMs, clockwise.
        Second, set channels to different RPMs, counterclockwise.
        Finally, stop.
        """
        for i in range(1,self.settings["num_channels"]+1):
            self.set_channel_rpm(channel=i, rpm=i)
            self.start(channel=i)
        time.sleep(2)
        for i in range(1,self.settings["num_channels"]+1):
            self.set_channel_direction(channel=i, clockwise=False)
            self.set_channel_rpm(channel=i, rpm=i*20)
        time.sleep(2)
        self.stop_all()

    def set_channel_direction(self, channel=1, clockwise=True, **kwargs):
        """ Set the specified channel to cw motion if clockwise is True, ccw otherwise. """
        if clockwise:
            self.settings["direction"][channel] = "Clockwise"
            message = self.send_command("{}J".format(channel), **kwargs)
        else:
            self.settings["direction"][channel] = "Counter-clockwise"
            message = self.send_command("{}K".format(channel), **kwargs)
        return message

    def set_channel_mode(self, channel=1, mode="RPM", **kwargs):
        """
        Set the operating mode of the channel, eg. RPM, Volume, etc.
        """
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
        """
        Return the addressing mode of the device.
        """
        message = self.send_command("1~", response_type="data", **kwargs)
        return int(message)

    def get_serial_number(self, **kwargs):
        """
        Return the serial number of the device.
        """
        message = self.send_command("1xS", response_type="data", **kwargs)
        return message

    def stop(self, channel=1, **kwargs):
        """
        Stop a given channel by index.
        """
        message = self.send_command("{}I".format(channel), **kwargs)
        return message

    def stop_all(self, **kwargs):
        """
        Stop all channels.
        """
        for i in range(1,self.settings["num_channels"]+1):
            self.stop(channel=i, **kwargs)

    def start(self, channel=1, **kwargs):
        """
        Start a given channel by index.
        """
        message = self.send_command("{}H".format(channel), **kwargs)
        return message

    def start_all(self, **kwargs):
        """
        Start all channels
        """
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
        self.settings["rpm"][channel] = rpm
        return message

    def set_channel_volume(self, channel=1, volume=1, unit="mL"):
        """
        Sets the volume of the selected channel, for use in dispensing modes.
        """
        #convert volume to mL
        volume_ml = volume * reglo_icc_volume_to_ml_conversion_map[unit]
        self.settings["volume"][channel] = volume_ml
        #get mantissa and strip decimal place.
        volume_man_str = str(fman(volume_ml)).replace(".", "")
        #take only the first 4 digits of mantissa, fill with 0 if not long enough.
        volume_man_str = volume_man_str[0:4].ljust(4, "0")
        volume_exp_str = str(abs(fexp(volume_ml)))
        if fexp(volume_ml) >= 0:
            volume_exp_sign = "+"
        else:
            volume_exp_sign = "-"
        # print(volume_man_str, volume_exp_sign, volume_exp_str)
        message = self.send_command("{}v{}{}{}".format(channel, volume_man_str, volume_exp_sign, volume_exp_str), response_type="data")
        return message

    def set_channel_time(self, channel=1, time=1, unit="seconds"):
        """
        Sets the operating time of the channel, for use in timed operating modes.
        """
        #convert time to seconds.
        time_in_seconds = time * reglo_icc_time_to_seconds_conversion_map[unit]
        self.settings["time"][channel] = time_in_seconds
        time_in_deciseconds = time_in_seconds*10
        #bound time between 0 and 35,964,000
        time_in_deciseconds = int(min(35964000, max(time_in_deciseconds, 0)))
        time_str = str(time_in_deciseconds).zfill(8)
        message = self.send_command("{}xT{}".format(channel, time_str))
        return message

    def set_channel_pause(self, channel=1, time=1, unit="seconds"):
        """
        Sets the pause time of the channel, for use in cyclic operating modes.
        """
        #convert time to seconds.
        time_in_seconds = time * reglo_icc_time_to_seconds_conversion_map[unit]
        self.settings["pause"][channel] = time_in_seconds
        time_in_deciseconds = time_in_seconds*10
        #bound time between 0 and 35,964,000
        time_in_deciseconds = int(min(35964000, max(time_in_deciseconds, 0)))
        time_str = str(time_in_deciseconds).zfill(8)
        message = self.send_command("{}xP{}".format(channel, time_str))
        return message

    def set_channel_cycles(self, channel=1, cycles=1):
        """
        Sets the number of cycles for the channel, for use in cyclic operating modes.
        """
        cycles = int(min(9999, max(cycles, 0)))
        self.settings["cycles"][channel] = cycles
        cycles_str = str(cycles).zfill(4)
        message = self.send_command("{}\"{}".format(channel, cycles_str))
        return message

    def get_mode_settings(self):
        """
        Returns saved mode settings.
        """
        return list(self.settings["mode"].values())

    def get_rpm_settings(self):
        """
        Returns saved RPM settings.
        """
        return list(self.settings["rpm"].values())

    def get_direction_settings(self):
        """
        Returns saved direction settings.
        """
        return list(self.settings["direction"].values())

    def get_volume_settings(self):
        """
        Returns saved volume settings.
        """
        return list(self.settings["volume"].values())

    def get_time_settings(self):
        """
        Returns saved time settings.
        """
        return list(self.settings["time"].values())

    def get_pause_settings(self):
        """
        Returns saved pause settings.
        """
        return list(self.settings["pause"].values())

    def get_cycles_settings(self):
        """
        Returns saved cycle settings.
        """
        return list(self.settings["cycles"].values())

    # The pump is only able to determine if ANY of the channels are running
    # and is unable to determine if any channel is operating indepedently.
    # Therefore, the below is_channel_running methods are useless.

    def is_busy_any(self, channel=1):
        message = self.send_command("{}E".format(channel))
        if message == "+":
            return True
        else:
            return False
