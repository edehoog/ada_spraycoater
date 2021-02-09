import random
import time

class EmulatedHotPlateController():
    def __init__(self):
        print("Emulated hot plate instiantiated.")
        self.name = "Hot plate"
        self.temp_setpoint = 0
        self.ramp_setpoint = 0
        self.unit_setpoint = "C"

        self.timer = 0 #timer in seconds
        self.verbose = False

    def send_command(self, cmd_str=""):
        if self.verbose:
            print("{} sent command: {}".format(self.name, cmd_str))

    def get_serial_number(self):
        self.send_command("v")
        serial_number = "HP"+str(random.randint(0,99))
        sleep_time = 0.3*random.random()
        time.sleep(sleep_time)
        return serial_number

    def get_plate_temperature(self):
        self.send_command("a")
        sleep_time = 0.3*random.random()
        time.sleep(sleep_time)
        random_temp = self.temp_setpoint + random.randint(-5, 5)
        return str(random_temp)

    def get_probe_temperature(self):
        self.send_command("b")
        sleep_time = 0.3*random.random()
        time.sleep(sleep_time)
        random_temp = self.temp_setpoint + random.randint(-5, 5)
        return str(random_temp)


    def get_timer(self):
        self.send_command("c")
        self.time_step()
        time = self.get_time_string()
        groups = [time[i:i+2] for i in range(0, len(time), 2)]
        return ":".join(groups)

    def set_timer(self, time):
        self.timer = self.convert_time_to_seconds(time)
        return self.send_command("C{}".format(time))

    def get_target_ramp(self):
        return str(self.ramp_setpoint)

    def set_target_ramp(self, ramp):
        message = self.send_command("D{}".format(ramp))
        self.ramp_setpoint = int(ramp)
        return message

    def get_target_temperature(self):
        return str(self.temp_setpoint)

    def set_target_temperature(self, temp):
        message = self.send_command("E{}".format(temp))
        self.temp_setpoint = int(temp)
        return message

    def get_temp_units(self):
        self.send_command("h")
        return self.unit_setpoint

    def set_temp_units(self, unit):
        self.unit_setpoint = unit
        return self.send_command("H{}".format(unit))

    def set_heater_off(self, arg=None):
        return self.send_command("K")

    def time_step(self):
        if self.timer > 0:
            self.timer -= 1

    def convert_time_to_seconds(self, formatted_time):
        seconds = int(formatted_time[-2:])
        seconds += 60*int(formatted_time[2:4])
        seconds += 60*60*int(formatted_time[0:2])
        return seconds

    def get_time_string(self):
        nums = []
        time = self.timer
        num_hours = int(time/60/60)
        nums.append(str(num_hours).zfill(2))
        time -= num_hours*60*60

        num_mins = int(time/60)
        nums.append(str(num_mins).zfill(2))
        time -= num_mins*60

        num_secs = int(time)
        nums.append(str(num_secs).zfill(2))

        return "".join(nums)
