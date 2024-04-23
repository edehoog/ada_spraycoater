import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint
try:
    from src.spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params
except ModuleNotFoundError as e:
    from spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params
import logging

logger = logging.getLogger(__name__)

def spray_script(sc):
    sc.nozzle.spray_on(power=50, air_flow_rate=75)
    for i in range(10):
        logger.info(i)
        # logger.info(sc.ard.read_generator_error())
        time.sleep(1)
    sc.nozzle.spray_off()
