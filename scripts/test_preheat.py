import time
from src.spraycoater.arduino_controller import DumbHotPlate
import matplotlib.pyplot as plt
import logging

logger = logging.getLogger(__name__)

def spray_script(sc):
    # preheat_temp = 20 # to cool down all the way to ambient
    preheat_temp = 280
    ramp = 0.1
    sc.preheat(target_temp=preheat_temp, temp_eps=5, ramp=ramp)
    # while sc.hot_plate.surface_temperature < 25 or sc.hot_plate.surface_temperature > 35:
    while sc.hot_plate.mode == "ramp":
        logger.info(f"Setpoint: {sc.hot_plate.temp_pid.setpoint}, measurement: {sc.hot_plate.surface_temperature}")
        time.sleep(1)
    logger.info(f"Changing from ramp mode to fixed temperature mode.")
    for i in range(120):
        logger.info(f"Setpoint: {sc.hot_plate.temp_pid.setpoint}, measurement: {sc.hot_plate.surface_temperature}")
        time.sleep(1)
    logger.info("Overriding preheat")
    sc.wait_for_temp(desired_temp=preheat_temp, temp_eps=5, timeout=7200, polling_period=2)
    logger.info("Finished waiting for temperature.")

    logger.info("Cooling down now.")
    sc.preheat(target_temp=20, temp_eps=5, ramp=ramp)
    # while sc.hot_plate.surface_temperature < 25 or sc.hot_plate.surface_temperature > 35:
    while sc.hot_plate.mode == "ramp":
        logger.info(f"Setpoint: {sc.hot_plate.temp_pid.setpoint}, measurement: {sc.hot_plate.surface_temperature}")
        time.sleep(1)
    logger.info(f"Changing from ramp mode to fixed temperature mode.")
    for i in range(120):
        logger.info(f"Setpoint: {sc.hot_plate.temp_pid.setpoint}, measurement: {sc.hot_plate.surface_temperature}")
        time.sleep(1)

    sc.hot_plate.shut_off()
    time.sleep(5)

