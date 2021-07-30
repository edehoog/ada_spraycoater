import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point
import logging

try:
    from src.spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params
except ModuleNotFoundError as e:
    from spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params

logger = logging.getLogger(__name__)

def spray_script(SCController):

    exp_params = get_experimental_params()
    non_exp_params = get_non_experimental_params()


    SCController._parent.initialize_parameters(**non_exp_params)
    SCController.motors.home_all_axes()

    SCController.add_to_preheat_queue(50)
    SCController.add_to_preheat_queue(100)

    logger.info("Will perform a spray in 10s")
    time.sleep(10)
    logger.info("Spraying now")
    SCController.perform_spraycoat(parameters=exp_params)

    logger.info("Will perform a spray in 10s")
    time.sleep(10)
    logger.info("Spraying now")
    SCController.perform_spraycoat(parameters=exp_params)

    SCController.perform_spraycoat(parameters=exp_params)
