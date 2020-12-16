from spraycoater_controller.dicts_lists import spraycoater_maps
from spraycoater_controller.point import *
import time

def spray_script(SCController):
    # This is the script for the video for Kevan's GM to showcase a nice Pd spray
    # The chemistry is Pd in Acac (30mg/mL) mixed with ACN

################################## PARAMETERS #####################################

    # define 96 well plate indexing (index from 0,0 in the bottom left corner)
    x_index = 3
    y_index = 0

    ### define PATTERN parameters ###
    len = 50  # the length of the pattern in mm
    width = 12  # the width of the pattern in mm. If n_lines is 1, set to 0.
    n_lines = 10   # the number of spray lines
    n_passes = 2  # number of time the pattern repeats and passes over itself
    dx = width / n_lines  # the incremental distance between each spray pass in mm
    pause = 10  # pause time between passes to allow extra time for combustion
    # pattern coordinates from the top left of the slide
    center_offsetx = 1.5
    pattern_startx = 12.7 - width / 2 + center_offsetx
    pattern_starty = 12  # distance from the top edge of the slide


    ### define SPRAY parameters ###
    volume = 130  # amount of spray deposited
    flowrate = 3 / 1000  # the flow rate of spray in mL/s
    t = volume / flowrate / n_lines / n_passes / 1000  # the amount of time sprayed per line in seconds
    h = 8  # height above sample in mm
    power = 50  # power of ultrasonic generator in PWM value (0-255). 127 = 3 Watts
    air_pressure = 20  # manual adjustment of air pressure in the nozzle in psi (as read manually by the gauge)
    # ink loading parameters
    draw_volume = 130 / 1000  # volume of ink to draw. Should be slightly more than spray volume (10uL)
    air_gap = 25 / 1000  # volume of air between backing solvent and ink


##################################### SCRIPT SET UP ########################################

    # set up script
    cavro = SCController._controllers["cavro"]
    motors = SCController._controllers["motors"]
    slide_locs = spraycoater_maps["slide_corners"]
    rinse_loc = spraycoater_maps["sample_trays"][5]
    well1 = spraycoater_maps["96 well plate bottom left"]
    dx_well = Point({  # space between wells
        "x": 9}, units="mm")
    dy_well = Point({  # space between wells
        "y": 9}, units="mm")
    up = Point({  # upwards motion
        "z": 20}, units="mm")

    time.sleep(5)

################################### INITIALIZATION PROCEDURE ########################################
    # PLEASE NOTE: Run the load new solvent function, if you haven't already


##################################### LOAD AND SPRAY #########################################


        ############## RINSE PROCEDURE ###############

    # SCController.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
    # # draw from h2o vial so there is now ~1.5mL in
    # cavro.load_water(0, 0.5, "mL", return_after=True)
    # # rinse 0.5 mL
    # SCController.mist(0.5, "mL", speed=0.2, return_after=False, wait=True)

    ################ LOAD AND SPRAY ##################

    # move to 96 well plate positions
    # well_loc = well1 + x_index * dx_well + y_index * dy_well
    # SCController.nozzle.move_to(point=well_loc + up, safe=True, wait_until_idle=True)
    # # create air gap with backing solvent
    # SCController.draw_nozzle(air_gap, "mL", stay_retracted=True)
    # # draw liquid from vessel using the extended needle
    # SCController.nozzle.extend()
    # SCController.nozzle.move_to(point=well_loc, safe=False, wait_until_idle=True)
    # SCController.draw_nozzle(draw_volume, "mL")
    #
    # # double pickup
    # well2_loc = well1 + (x_index+1) * dx_well + y_index * dy_well
    # SCController.nozzle.move_to(point=well2_loc + up, safe=True, wait_until_idle=True)
    # SCController.nozzle.extend()
    # SCController.nozzle.move_to(point=well2_loc, safe=False, wait_until_idle=True)
    # SCController.draw_nozzle(-0.01, "mL")
    # SCController.draw_nozzle(draw_volume+0.01, "mL")

    # triple pickup
    # well3_loc = well1 + (x_index + 2) * dx_well + y_index * dy_well
    # SCController.nozzle.move_to(point=well3_loc + up, safe=True, wait_until_idle=True)
    # SCController.nozzle.extend()
    # SCController.nozzle.move_to(point=well3_loc, safe=False, wait_until_idle=True)
    # SCController.draw_nozzle(-0.01, "mL")
    # SCController.draw_nozzle(draw_volume+0.01, "mL")

    # move to slide location
    # for slide_loc in slide_locs:
    for slide_loc in slide_locs:
        spray_loc = slide_loc
        spray_loc.p["x"] = spray_loc.p["x"] + pattern_startx / 10
        spray_loc.p["y"] = spray_loc.p["y"] - pattern_starty / 10
        spray_loc.p["z"] = (75 - h) / -10
        SCController.nozzle.move_to(point=spray_loc, safe=True, wait_until_idle=True)

        # now at top centre of slide, begin linear pattern spray. Starts in top left of pattern
        SCController.linear_pattern_spray(len, dx, n_lines, n_passes, t, flowrate, power, pause)
#
# ################################### RINSE PROCEDURE ########################################
#
#     SCController.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
#     # draw from h2o vial so there is now ~1.5mL in
#     cavro.load_water(0, 0.5, "mL", return_after=True)
#     # rinse 0.5 mL
#     SCController.mist(0.5, "mL", speed=0.2, return_after=False, wait=True)
#     # wipe off tip on sponge
#
#     #Print a temperature reading
#     nidaq = SCController._controllers["nidaq"]
#     meas = nidaq.take_temp_measurement()
#     print(round(meas[1][0]))

    motors.home_all_axes()

