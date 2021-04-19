import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint

def spray_script(sc):
    sc.ultrasonic_dip(repeats=3, period=4, purge_time=10)
    sc.nozzle.move_to(NozzlePoint())
