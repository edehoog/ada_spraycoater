import time
from src.spraycoater.arduino_controller import DumbHotPlate
import matplotlib.pyplot as plt
import logging

logger = logging.getLogger(__name__)

def spray_script(sc):
    preheat_temp = 100
    sc.preheat(target_temp=preheat_temp, temp_eps=5)
    # while sc.hot_plate.surface_temperature < 25 or sc.hot_plate.surface_temperature > 35:
    while sc.hot_plate.surface_temperature < preheat_temp-10 or sc.hot_plate.surface_temperature > preheat_temp+10:
        logger.info(f"Setpoint: {sc.hot_plate.temp_pid.setpoint}, measurement: {sc.hot_plate.surface_temperature}")
        time.sleep(1)
    for i in range(20):
        logger.info(f"Setpoint: {sc.hot_plate.temp_pid.setpoint}, measurement: {sc.hot_plate.surface_temperature}")
        time.sleep(1)
    logger.info("Overriding preheat")
    sc.wait_for_temp(desired_temp=150, temp_eps=5, timeout=7200, polling_period=2)
    logger.info("Finished waiting for temperature.")

