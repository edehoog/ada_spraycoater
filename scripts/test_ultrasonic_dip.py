import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point

def spray_script(sc):
    sc.ultrasonic_dip(repeats=5, period=2)
