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
        This test will test the preheat interrupt as such:
            1. Set the max preheat time to 5 seconds
            2. Add an item to the preheat queue, which will start the preheat operation.
            3. Wait for 10 seconds, during which the preheat time should kick in and interrupt the preheat
            4. Add an item to the preheat queue, which will start the preheat operation.
            5. Add an item to the preheat queue, which will load up another potential preheat.
            6. Perform a spraycoat, which should cancel the existing preheat and perform a spray.
            7. After the spray wait for 10s, during which time the final preheat should expire.
    """
    time.sleep(5)
    logger.info("Setting watchdog preheat time")
    SCController.status_watchdog.max_preheat_time = 5
    logger.info("Adding preheat #1")
    SCController.add_to_preheat_queue(50)
    logger.info("Sleeping for 10s, please check for preheat interrupt.")
    time.sleep(10)

    exp_params = get_experimental_params()
    non_exp_params = get_non_experimental_params()
    exp_params["combustion_temp"] = 50
    SCController._parent.initialize_parameters(**non_exp_params)
    SCController.motors.home_all_axes()

    SCController._set_status_update("Idle")
    logger.info("Adding preheat #2")
    SCController.status_watchdog.max_preheat_time = 5
    SCController.add_to_preheat_queue(50)
    logger.info("Adding preheat #3")
    SCController.add_to_preheat_queue(50)

    logger.info("Performing spray, please look for preheat cancel.")
    SCController.perform_spraycoat(parameters=exp_params)

    logger.info("Sleeping for 10s, please check for preheat interrupt.")
    time.sleep(10)


