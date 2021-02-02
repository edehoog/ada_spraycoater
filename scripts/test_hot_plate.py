import time
from arduino_controller import DumbHotPlate

def spray_script(sc):
    print("Hi")
    dhp = DumbHotPlate(sc._controllers["arduino"], sc._controllers["nidaq"])
    time.sleep(5)
