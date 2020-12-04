from central_controller import CentralController

################################################
"""
To run your headless script:
    - Import your .py file as test_to_run (example below)
    - Define the script function as test_script (example in scripts directory)

Dullahan will take care of the rest.
"""

# from scripts import test0 as test_to_run
from scripts import test1 as test_to_run
# from scripts import mytestfile as test_to_run

################################################
class Dullahan(CentralController):
    def __init__(self):
        self.init_all()

    def run(self):
        test_to_run.test_script(self.spraycoater)

    @property
    def spraycoater(self):
        return self.controllers["spraycoater"]

def main():
    dullahan = Dullahan()
    dullahan.run()

if __name__ == "__main__":
    main()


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
