import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point
import logging
logger = logging.getLogger(__name__)

def spray_script(SCController):
    nozzle = SCController.nozzle
    num_repeats = 10
    delay_time = 1

    for i in range(num_repeats):
        nozzle.set_shroud_air_flow(flow_rate=100, type="%")
        time.sleep(delay_time)
        nozzle.set_shroud_air_flow(flow_rate=0, type="%")
        time.sleep(delay_time)
    logger.info('Test Finished.')