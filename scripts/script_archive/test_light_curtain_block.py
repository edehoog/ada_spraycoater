import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point
import logging
logger = logging.getLogger(__name__)

def spray_script(SCController):
    while True:
        logger.info("Extend")
        SCController.nozzle.extend()
        time.sleep(1)
        logger.info("Retract")
        SCController.nozzle.retract()
        time.sleep(1)
        logger.info("Spray on 50")
        SCController.nozzle.spray_on(power=50)
        time.sleep(1)
        logger.info("Spray off")
        SCController.nozzle.spray_off()
        time.sleep(1)
