import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint


def spray_script(SCController):

    sonicate_time = 600
    initial_time = time.time()

    SCController.sonicate_bath(state=True)
    while (time.time() - initial_time) < sonicate_time:
        # do nothing
        a=5
    SCController.sonicate_bath(state=False)
