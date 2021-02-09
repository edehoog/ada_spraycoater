import time
from arduino_controller import DumbHotPlate
import matplotlib.pyplot as plt

def spray_script(sc):
    print("Testing ultrasonic bath.")
    print("Bath ON")
    ard = sc._controllers["arduino"]
    ard.set_pin_high(30)
    time.sleep(5)
    print("Bath OFF")
    ard.set_pin_low(30)
