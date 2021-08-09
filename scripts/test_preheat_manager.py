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

    """
        This test will test the preheat queue as such:


    """

    exp_params = get_experimental_params()
    non_exp_params = get_non_experimental_params()
    exp_params["combustion_temp"] = 50

    SCController._parent.initialize_parameters(**non_exp_params)

    SCController.add_to_preheat_queue(50)

    SCController.motors.home_all_axes()

    SCController.add_to_preheat_queue(55)

    logger.info("Will perform a spray in 10s")
    time.sleep(10)
    logger.info("Spraying now")
    exp_params["combustion_temp"] = 50
    SCController.perform_spraycoat(parameters=exp_params)

    SCController.add_to_preheat_queue(60)

    logger.info("Will perform a spray in 10s")
    time.sleep(10)
    logger.info("Spraying now")
    exp_params["combustion_temp"] = 55
    SCController.perform_spraycoat(parameters=exp_params)

    exp_params["combustion_temp"] = 60
    SCController.perform_spraycoat(parameters=exp_params)
