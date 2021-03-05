from src.spraycoater.central_controller import CentralController
import sys
################################################
"""
To run your headless script:
    - Import your .py file as test_to_run (example below)
    - Define the script function as test_script (example in scripts directory)

Dullahan will take care of the rest.
"""

from scripts import CR_NL_Thor as test_to_run
# from scripts import PdNafion_20210120 as test_to_run
# from scripts import CRandBPM as test_to_run
# from scripts import CRandBPM_duplicate as test_to_run
# from scripts import move_to_vial_platform as test_to_run
# from scripts import test_perform_spraycoat as test_to_run
# from scripts import test_manual_vial as test_to_run
# from scripts import load_new_solvent as test_to_run
# from scripts import reload_solvent as test_to_run
# from scripts import video_20201214 as test_to_run
# from scripts import test_bath as test_to_run
# from scripts import test0 as test_to_run
# from scripts import test_hot_plate_setpoints as test_to_run
# from scripts import test_hot_plate as test_to_run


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

# # Legacy code for reference.
# def main():
#     cc = CentralController()
#     cc.init_all()
#     sc = SpraycoaterController(cc.controllers)
#
# ##############################################################################
#
#     test.test_func(sc)
#
# ##############################################################################
#
# if __name__ == "__main__":
#     main()
