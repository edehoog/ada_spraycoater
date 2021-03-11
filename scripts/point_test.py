import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint

def spray_script(SCController):
    a = Point({"x": 20, "y": -50}, "cm")
    print(a)
    b = Point({"x": -10, "y": -20}, "mm")
    print(b)
    print(a + b)
    print(a - b)
    print(2*a)
    print(a*2)
    print(a*0 + b)
    # print(a+5)
    print(-a)
    print(a.magnitude_in_meters())
    a = Point({"x": 20, "y": -50, "z": -90}, "mm")
    print(NozzlePoint(a))
    print(NozzlePoint(a).as_point())

    a = Point({"x": 20, "y": -50, "z": -75}, "mm")
    print(NozzlePoint(a))
    print(NozzlePoint(a).as_point())

    a = Point({"x": 20, "y": -50, "z": -74}, "mm")
    print(NozzlePoint(a))
    print(NozzlePoint(a).as_point())
