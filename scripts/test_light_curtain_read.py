import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point
import logging
logger = logging.getLogger(__name__)

def spray_script(SCController):
    while True:
        time.sleep(1)
        light_curtain_status = SCController.ard.read_light_curtain()
        logger.info(f"Light curtain status: {bool(light_curtain_status)}")

