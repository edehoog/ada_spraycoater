import time
from src.spraycoater.arduino_controller import DumbHotPlate
import matplotlib.pyplot as plt

def spray_script(sc):
    print("Start DumbHotPlate test")
    dhp = sc.hot_plate
    dhp.set_temp(10)
    while True:
        dhp.enable_air_cooling = True
        print("COOLING ON")
        time.sleep(5)
        print("COOLING OFF")
        dhp.enable_air_cooling = False
        time.sleep(5)