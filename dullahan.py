from src.spraycoater.central_controller import CentralController
import sys
import logging
import os
import time
from src.spraycoater.tools.init_logging import get_logger

# logger = get_logger(dir_path="logs", log_level=logging.INFO)
# filename = os.path.join("logs", time.strftime("%Y%m%d_%H%M%S") +".txt")
# logging.basicConfig(filename=filename, level=logging.INFO)
################################################
"""
To run your headless script:
    - Import your .py file as test_to_run (example below)
    - Define the script function as test_script (example in scripts directory)

Dullahan will take care of the rest.
"""

# from scripts import test_manual_vial as test_to_run
# from scripts import test_manual_vial_NC as test_to_run
# from scripts import test_generator_error as test_to_run
# from scripts import test_manual_vial as test_to_run
# from scripts import test_light_curtain_read as test_to_run
# from scripts import test_flight_check_20210330 as test_to_run
# from scripts import test_ultrasonic_dip as test_to_run
# from scripts import test_point_compare as test_to_run
# from scripts import test_preheat as test_to_run
from scripts import MultiPaper_20210531 as test_to_run
################################################
class Dullahan(CentralController):
    def __init__(self):
        CentralController.__init__(self)
        self.init_all()

    def run(self):
        test_to_run.spray_script(self.spraycoater)

    @property
    def spraycoater(self):
        return self.controllers["spraycoater"]

def main():
    dullahan = Dullahan()
    dullahan.run()
    sys.exit(0)
    print("Finished")
if __name__ == "__main__":
    main()
    print("Finished2")
