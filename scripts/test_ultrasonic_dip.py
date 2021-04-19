import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint

def spray_script(sc):
    for i in range(10):
        sc.ultrasonic_dip(repeats=10, period=2, purge_time=5)
    sc.nozzle.move_to(NozzlePoint())
