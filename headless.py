import sys
from central_controller import SpraycoaterController
from zaber_motion.ascii import AxisType

def main():
    sc = SpraycoaterController()
    # sc.test_sequence()
    print("Finished")
    # print(str(AxisType.LINEAR)=="AxisType.LINEAR")

if __name__ == "__main__":
    main()
