import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point
import logging
logger = logging.getLogger(__name__)

def spray_script(SCController):
    while True:
        time.sleep(1)
        light_curtain_status = SCController.is_light_curtain_blocked()
        logger.info(f"Is the light curtain blocked?: {light_curtain_status}")

