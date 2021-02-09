from src.spraycoater.spraycoater_controller import SpraycoaterController

def main():
    sc = SpraycoaterController()
    # sc.test_sequence()
    # sc.nozzle.test()
    # sc.hot_plate.test()
    # sc.test_array()
    sc.spray_script()
    # sc.test_tecan()
    # sc.test_positions()
    sc.nozzle.trigger_on()
    sc.nozzle.set_generator_power(10,"%")

if __name__ == "__main__":
    main()
