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
        # sleep_time = random.randint(3, 5)
        # print("Serial number: Sleeping for {} seconds".format(sleep_time))
        # time.sleep(sleep_time)
        return serial_number

    def get_plate_temperature(self):
        self.send_command("a")
        # sleep_time = random.randint(3, 5)
        # print("Plate temp: Sleeping for {} seconds".format(sleep_time))
        # time.sleep(sleep_time)
        random_temp = random.randint(0, 99)
        return str(random_temp)

    def get_probe_temperature(self):
        self.send_command("b")
        # sleep_time = random.randint(3, 5)
        # print("Probe temp: Sleeping for {} seconds".format(sleep_time))
        # time.sleep(sleep_time)
        random_temp = random.randint(0, 99)
        return str(random_temp)
