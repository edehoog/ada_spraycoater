from spraycoater_controller.dicts_lists import spraycoater_maps
from spraycoater_controller.point import *
import time

def spray_script(SCController):
# Troubleshooting an issue where is dispenses more than requested

################################## PARAMETERS #####################################

    ### define PATTERN parameters ###
    len = 40  # the length of the pattern in mm
    width = 12  # the width of the pattern in mm. If n_lines is 1, set to 0.
    n_lines = 2  # the number of spray lines
    n_passes = 2  # number of time the pattern repeats and passes over itself
    dx = width / n_lines  # the incremental distance between each spray pass in mm
    pause = 1  # pause time between passes to allow extra time for combustion
    # pattern coordinates from the top left of the slide
    center_offsetx = 1.5
    pattern_startx = 12.7 - width / 2 + center_offsetx
    pattern_starty = 12  # distance from the top edge of the slide

    ### define SPRAY parameters ###
    volume = 50  # amount of spray deposited
    flowrate = 5 / 1000  # the flow rate of spray in mL/s
    t = volume / flowrate / n_lines / n_passes / 1000  # the amount of time sprayed per line in seconds
    h = 8  # height above sample in mm
    power = 50  # power of ultrasonic generator in PWM value (0-255). 127 = 3 Watts
    air_pressure = 6  # manual adjustment of air pressure in the nozzle in psi (as read manually by the gauge)
    # ink loading parameters
    draw_volume = 135 / 1000  # volume of ink to draw. Should be slightly more than spray volume (10uL)
    air_gap = 25 / 1000  # volume of air between backing solvent and ink



##################################### SCRIPT SET UP ########################################

    # set up script
    slide_locs = spraycoater_maps["slide_corners"]

##################################### LOAD AND SPRAY #########################################

    #for slide_loc in slide_locs:
    slide_loc = slide_locs[1]
    spray_loc = slide_loc
    spray_loc.p["z"] = (75 - h) / -10

    SCController.nozzle.move_to(point=spray_loc, safe=True, wait_until_idle=True)
    # now at top centre of slide, begin linear pattern spray. Starts in top left of pattern
    path = Point({  # path of spray movement
                "x": 0,
                "y": -len}, units="mm")


    # set speeds of motors
    m = SCController._controllers["motors"]
    pump = SCController._controllers["cavro"]
    #pump.load_water(0, 0.5, "mL", return_after=True)

    cavro_volume_change, cavro_pump_time = SCController.linear_pattern_spray(len, dx, n_lines, n_passes, t, flowrate, power, pause)

    sprayed_vol = cavro_volume_change
    real_time = cavro_pump_time
    real_flowrate = sprayed_vol / real_time

    input_vol = volume
    requested_vol = flowrate*t*n_passes*n_lines
    requested_flowrate = volume/(t*n_lines*n_passes)/1000
    requested_t = t*n_lines*n_passes
    print([requested_vol, sprayed_vol])
    print([requested_t, real_time])
    print([requested_flowrate, real_flowrate])


