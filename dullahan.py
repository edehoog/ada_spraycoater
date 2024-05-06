from src.spraycoater import Spraycoater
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
# from scripts import GDE10by10_20230517 as test_to_run
# from scripts import test_perform_spraycoat as test_to_run
from scripts import E0004_membrane_spraycoater_sustainion as test_to_run
# from scripts import test_generator_error as test_to_run
# from scripts import test_hot_plate_setpoints as test_to_run

################################################
class Dullahan(Spraycoater):
    def __init__(self):
        Spraycoater.__init__(self)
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
