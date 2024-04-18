import time
from src.spraycoater.arduino_controller import DumbHotPlate
import matplotlib.pyplot as plt
import logging
try:
    from src.spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params
except ModuleNotFoundError as e:
    from spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params

from simple_pid import PID as pid_control
logger = logging.getLogger(__name__)

def spray_script(sc):


    # nep = get_non_experimental_params()
    # ep = get_experimental_params()
    # ep["combustion_temp"] = 50
    # # SCController.initialize_parameters(**nep)
    #
    # non_exp_params = get_non_experimental_params()
    # sc.initialize_parameters(**non_exp_params)
    #
    # time.sleep(5) # give it some time to settle

    sc._wait_for_temp(desired_temp=20, temp_eps=5, timeout=7200, polling_period=2)
    logger.info("Finished waiting for temperature.")


