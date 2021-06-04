import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint


def spray_script(SCController):

    draw_volume = 0.3


    petri_dish = NozzlePoint({ "x": 100.00,
                                "y": -250,
                                "z": -50}, units="mm")

    up = NozzlePoint({"z": 10}, units="mm")


    ''' Start of Script'''

    # SCController.motors.home_all_axes()


    """ Draw from container """


    #SCController.nozzle.move_to(point=petri_dish, safe=True, wait_until_idle=True)

    # draw
    # vol = SCController.draw_nozzle(0.05,"mL", engage_needle=False)
    # print(vol)
    #
    # SCController.nozzle.move_to(point=petri_dish+up, safe=False, wait_until_idle=True)

    SCController.hot_plate.set_temp(192.4)
    SCController.wait_for_temp(desired_temp=192.4)




