from spraycoater_controller import SpraycoaterController
from central_controller import CentralController
from scripts import test

def main():
    cc = CentralController()
    cc.init_all()
    sc = SpraycoaterController(cc.controllers)

##############################################################################

    test.test_func(sc)

##############################################################################

if __name__ == "__main__":
    main()
