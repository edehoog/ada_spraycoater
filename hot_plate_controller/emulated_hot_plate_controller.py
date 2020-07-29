import random
import time

class EmulatedHotPlateController():
    def __init__(self):
        print("Emulated hot plate instiantiated.")
        self.name = "Hot plate"

    def send_command(self, cmd_str=""):
        print("{} sent command: {}".format(self.name, cmd_str))

    def get_serial_number(self):
        self.send_command("v")
        serial_number = "HP"+str(random.randint(0,99))
        sleep_time = random.random()
        print("Serial number: Sleeping for {} seconds".format(sleep_time))
        time.sleep(2)
        return serial_number

    def get_plate_temperature(self):
        self.send_command("a")
        sleep_time = random.random()
        print("Plate temp: Sleeping for {} seconds".format(sleep_time))
        time.sleep(2)
        random_temp = random.randint(0, 99)
        return str(random_temp)

    def get_probe_temperature(self):
        self.send_command("b")
        sleep_time = random.random()
        print("Probe temp: Sleeping for {} seconds".format(sleep_time))
        time.sleep(2)
        random_temp = random.randint(0, 99)
        return str(random_temp)

    def get_target_temperature(self):
        random_temp = random.randint(0, 99)
        return random_temp

    def set_target_temperature(self, temp):
        message = self.send_command("E{}".format(temp))
        print(message)
        return message

    def get_target_ramp(self):
        random_temp = random.randint(0, 99)
        return random_temp

    def get_timer(self):
        time = self.send_command("c")
        time = time.decode()
        groups = [time[i:i+2] for i in range(0, len(time), 2)]
        return ":".join(groups)

    def set_timer(self, time):
        return self.send_command("C{}".format(time))

    def get_temp_units(self):
        return self.send_command("h")

    def set_temp_units(self, unit):
        return self.send_command("H{}".format(unit))

    def set_heater_off(self, arg=None):
        return self.send_command("K")
