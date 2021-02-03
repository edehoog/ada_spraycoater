import time
from arduino_controller import DumbHotPlate

def spray_script(sc):
    print("Start DumbHotPlate test")
    dhp = DumbHotPlate(sc._controllers["arduino"], sc._controllers["nidaq"])
    dhp.set_temp(110)

    while True:
        print(f"Slide temperature: {dhp.slide_temperature:.2f}, "
              f"Current temperature:{dhp.temperature:.2f}, "
              f"'mapped temperature':{dhp.temperature_mapped:.2f}")
        time.sleep(1)
    # for i in range(20):
    #     new_temp = 20 + i*10
    #     dhp.set_temp(new_temp)
    #     while dhp.temperature < new_temp:
    #         print(f"Setpoint:{new_temp}, current temperature:{dhp.temperature}, 'mapped temperature':{dhp.temperature_mapped}")
    #         time.sleep(1)