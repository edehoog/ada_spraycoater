from spraycoater_controller import SpraycoaterController

def main():
    sc = SpraycoaterController()
    # sc.test_sequence()
    # sc.test_hot_plate()
    sc.test_arduino()

if __name__ == "__main__":
    main()
