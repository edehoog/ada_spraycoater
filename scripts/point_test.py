import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint

def spray_script(SCController):
    a = Point({"x": 20, "y": -50}, "cm")
    print(a)
    b = Point({"x": -10, "y": -20}, "mm")
    print(b)

    assert a + b == Point({'x': 19.0, 'y': -52.0, 'z': 0.0, 'z1': 0.0, 'z2': 0.0}, "cm")
    assert a - b == Point({'x': 21.000000000000004, 'y': -48.0, 'z': 0.0, 'z1': 0.0, 'z2': 0.0}, "cm")
    assert 2*a == Point({'x': 40, 'y': -100, 'z': 0, 'z1': 0, 'z2': 0}, "cm")
    assert a*2 == Point({'x': 40, 'y': -100, 'z': 0, 'z1': 0, 'z2': 0}, "cm")

    assert a*0 + b == Point({'x': -1.0, 'y': -2.0, 'z': 0.0, 'z1': 0.0, 'z2': 0.0}, "cm")
    assert -a == Point({'x': -20, 'y': 50, 'z': 0, 'z1': 0, 'z2': 0}, "cm")

    print(a.magnitude_in_meters())
    a = Point({"x": 20, "y": -50, "z": -70, "z2": -10}, "cm")
    # print(a.point_in_meters())
    print(a)
    print("NozzlePoint in meters:", NozzlePoint(a).in_meters())
    print(NozzlePoint(a).as_point())
    print(NozzlePoint(a) + NozzlePoint(b))
    print(2*NozzlePoint(a) - NozzlePoint(b)/2)
    b = Point({"x": 20, "y": -50, "z": -70, "z2": -11}, "cm")
    print(a == b)
    # print(NozzlePoint(a).as_point())
