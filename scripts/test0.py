import time

def spray_script(sc):
    print("TEST0")
    motors = sc._controllers["motors"]
    motors.home_all_axes()

