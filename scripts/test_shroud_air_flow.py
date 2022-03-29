import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point
import logging
logger = logging.getLogger(__name__)

def spray_script(SCController):
    for i in range(5):
        nozzle = SCController.nozzle
        nozzle.set_shroud_air_flow(flow_rate=40 + i*10, type="%")
        time.sleep(6)
    nozzle.set_shroud_air_flow(flow_rate=0, type="%")
    # nozzle.set_shroud_air_flow(flow_rate=100, type="%")
    # time.sleep(6)
    # nozzle.set_shroud_air_flow(flow_rate=-1, type="%")
    # time.sleep(6)
    # nozzle.set_shroud_air_flow(flow_rate=0, type="%")
    # nozzle.set_shroud_air_flow(flow_rate=-1, type="%")
    # time.sleep(6)
    # nozzle.set_shroud_air_flow(flow_rate=0, type="%")

    # nozzle = SCController.nozzle
    # nozzle.spray_on(10,air_flow_rate=-1)
    # time.sleep(10)
    # nozzle.spray_off()
    # time.sleep(1)
    # nozzle.spray_on(10,air_flow_rate=100)
    # time.sleep(10)
    # nozzle.spray_off()