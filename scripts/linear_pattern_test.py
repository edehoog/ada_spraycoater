import time
from spraycoater_controller.dicts_lists import spraycoater_maps
from spraycoater_controller.point import *

def spray_script(SCController):
    # This script is for the spraying of Pd on Nafion for the THOR team
    # The chemistry is Pd in Acac (6mg/mL) mixed with ACN

################################## PARAMETERS #####################################

    ### define PATTERN parameters ###
    len = 20  # the length of the pattern in mm
    width = 0  # the width of the pattern in mm
    n_lines = 1  # the number of spray lines
    n_passes = 25  # number of time the pattern repeats and passes over itself
    dx = width / n_lines  # the incremental distance between each spray pass in mm

    ### define SPRAY parameters ###
    volume = 100  # amount of spray deposited in uL
    flowrate = 5 / 1000  # the flow rate of spray in mL/s
    t = volume / flowrate / n_lines / n_passes / 1000  # the amount of time sprayed per line in seconds
    h = 25  # height above sample in mm
    power = 50  # power of ultrasonic generator in %. 50% = 3 Watts
    pause = 0
    air_pressure = 4  # manual adjustment of air pressure in the nozzle in psi (as read manually by the gauge)

    pattern_startx = 12.7 - width / 2  # half the width of the slide minus half the pattern width
    pattern_starty = 15

    slide_locs = spraycoater_maps["slide_corners"]
    home_loc = spraycoater_maps["home"]


        ################ SPRAY ##################

        # move to slide location
    spray_loc = slide_locs[1]
    spray_loc.p["x"] = spray_loc.p["x"] + pattern_startx / 10
    spray_loc.p["y"] = spray_loc.p["y"] - pattern_starty / 10
    spray_loc.p["z"] = (75 - h) / -10
    SCController.nozzle.move_to(point=spray_loc, safe=True, wait_until_idle=True)

    # now at top centre of slide, begin linear pattern spray. Starts in top left of pattern
    nozzle_speed = len / t
    time0 = time.time()
    SCController.spray_backandforth(len, n_passes, nozzle_speed, flowrate, power, pause)
    time1 = time.time()
    amountsprayed = flowrate*(time1-time0)*1000
    print(amountsprayed)


    SCController.nozzle.move_to(point=home_loc, safe=True, wait_until_idle=True)




