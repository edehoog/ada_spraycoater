from spraycoater_controller import SpraycoaterController

def main():
    sc = SpraycoaterController()
    # sc.test_sequence()
    # sc.nozzle.test()
    # sc.hot_plate.test()
    # sc.test_array()
    sc.spray_script()
    # sc.test_positions()

if __name__ == "__main__":
    main()
