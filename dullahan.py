from src.spraycoater.central_controller import CentralController
import sys
import logging
################################################
"""
To run your headless script:
    - Import your .py file as test_to_run (example below)
    - Define the script function as test_script (example in scripts directory)

Dullahan will take care of the rest.
"""

# from scripts import CR_NL_Thor as test_to_run
# from scripts import PdNafion_20210120 as test_to_run
# from scripts import move_to_vial_platform as test_to_run
# from scripts import test_perform_spraycoat as test_to_run
from scripts import test_manual_vial as test_to_run
# from scripts import test_spray_error as test_to_run
# from scripts import test_circle_spray as test_to_run
# from scripts import test_compare_motion as test_to_run
# from scripts import test_hot_plate as test_to_run
# from scripts import point_test as test_to_run
# from scripts import test_motion as test_to_run
# from scripts import test_air_blade as test_to_run
# from scripts import test_flight_check as test_to_run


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
