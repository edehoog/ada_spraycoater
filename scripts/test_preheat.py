import time
from src.spraycoater.arduino_controller import DumbHotPlate
import matplotlib.pyplot as plt
import logging
try:
    from src.spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params
except ModuleNotFoundError as e:
    from spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params

from simple_pid import PID as pid_control
logger = logging.getLogger(__name__)

def spray_script(sc):

    non_exp_params = get_non_experimental_params()
    sc._parent.initialize_parameters(**non_exp_params)


    sc.use_air_blade = True
    cool_temp = 25
    logger.info(f"Cooling to {cool_temp} degrees.")
    sc.wait_for_temp(desired_temp=cool_temp, temp_eps=5, timeout=7200, polling_period=2)
    logger.info("Finished cooling.")

    sc.use_air_blade = False
    sc.hot_plate.ramp_pid = pid_control(10, 0.15, 0.01, setpoint=0, output_limits=(-0.2, 1.))
    preheat_temp = 280
    ramp = 0.05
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


    sc.use_air_blade = False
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

