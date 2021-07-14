import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point
import logging
logger = logging.getLogger(__name__)

def spray_script(SCController):
    for i in range(10):
        nozzle = SCController.nozzle
        nozzle.set_shroud_air_flow(flow_rate=i*10, type="%")
        time.sleep(10)
    nozzle.set_shroud_air_flow(flow_rate=0, type="%")
