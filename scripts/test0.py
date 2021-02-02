import time

def spray_script(sc):
    motors = sc._controllers["motors"]
    motors.home_all_axes()

