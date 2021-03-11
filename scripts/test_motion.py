import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint

home = Point({"x": 0, "y": 0, "z": 0, "z1": 0, "z2": 0}, "mm")

def motion_test(noz, point):
    noz.move_by(2*point, wait_until_idle=True)
    print(noz.get_current_point())
    time.sleep(1)
    noz.move_to(point, wait_until_idle=True)
    print(point)
    print(noz.get_current_point())
    time.sleep(1)
    noz.move_to(home, wait_until_idle=True)

def spray_script(SCController):
    noz = SCController.nozzle
    noz.home(wait_until_idle=True)
    # a = Point({"x": 100, "y": -100}, "mm")
    # motion_test(noz, a)
    # b = NozzlePoint(a)
    # motion_test(noz, b)
    # c = Point({"x": 0, "y": 0, "z": -37.5, "z1": 0, "z2": 0}, "mm")
    # motion_test(noz, c)
    d = NozzlePoint({"x": 0, "y": -10, "z": -40}, "mm")
    motion_test(noz, d)
    noz.move_by(d)
    print(noz.get_current_point())
    noz.move_by(d)
    print(noz.get_current_point())
    noz.move_by(-d)
    print(noz.get_current_point())


    manual_vial = NozzlePoint({ "x": 15.00,
                                "y": -237.84,
                                "z": -135.09}, units="mm")
    noz.move_to(manual_vial)
    time.sleep(2)
    noz.move_to(home)


    # a = NozzlePoint({"x": 20, "y": -50, "z": -70, "z2": -10}, "cm")
