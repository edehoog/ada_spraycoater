import time
from spraycoater_controller.dicts_lists import spraycoater_maps
from spraycoater_controller.point import *

def spray_script(SCController):
    # This script is for the spraying of Pd on Nafion for the THOR team
    # The chemistry is Pd in Acac (6mg/mL) mixed with ACN

################################## PARAMETERS #####################################

    ### define PATTERN parameters ###
    len = 30  # the length of the pattern in mm
    width = 12  # the width of the pattern in mm
    n_lines = 3  # the number of spray passes
    n_passes = 3  # number of time the pattern repeats and passes over itself
    dx = width / n_lines  # the incremental distance between each spray pass in mm

    ### define SPRAY parameters ###
    volume = 100  # amount of spray deposited
    flowrate = 1.5 / 1000  # the flow rate of spray in mL/s
    t = volume / flowrate / n_lines / n_passes / 1000  # the amount of time sprayed per line in seconds
    h = 25  # height above sample in mm
    power = 127  # power of ultrasonic generator in PWM value (0-255). 127 = 3 Watts
    air_pressure = 4  # manual adjustment of air pressure in the nozzle in psi (as read manually by the gauge)

    ### record any non-SprayCoater variables ###
    #substrate material
    #substrate temp
    #

    # define 96 well plate indexing (index from 0,0 in the bottom left corner)
    x_index = 0
    y_index = 0

##################################### SCRIPT SET UP ########################################

    # set up script
    cavro = SCController._controllers["cavro"]
    slide_locs = spraycoater_maps["slide_corners"]
    rinse_loc = spraycoater_maps["sample_trays"][5]
    sponge_loc = spraycoater_maps["sponge location"]
    well1 = spraycoater_maps["96 well plate bottom left"]
    dx_well = Point({  # space between wells
        "x": 9}, units="mm")
    dy_well = Point({  # space between wells
        "y": 9}, units="mm")
    up = Point({  # upwards motion
        "z": 20}, units="mm")

    # pattern coordinates from the top left of the slide

    pattern_startx = 12.7 - width / 2  # half the width of the slide minus half the pattern width
    pattern_starty = 6

################################### INITIALIZATION PROCEDURE ########################################
    # PLEASE NOTE: Run the load new solvent function, if you haven't already


##################################### LOAD AND SPRAY #########################################

    i = 2
    for slide_loc in slide_locs:

        ############## RINSE PROCEDURE ###############

        SCController.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
        # draw from h2o vial so there is now ~1.5mL in
        cavro.load_water(0, 0.5, "mL", return_after=True)
        # rinse 0.5 mL
        SCController.mist(0.5, "mL", speed=0.2, return_after=False, wait=True)
        # wipe off tip on sponge
        random_offset = SCController.random_within_circle(10)
        SCController.nozzle.move_to(point=sponge_loc + random_offset, safe=True, wait_until_idle=True)
        time.sleep(0.5)
        SCController.nozzle.move_to(point=sponge_loc + random_offset + up, safe=False, wait_until_idle=False)

        ################ LOAD AND SPRAY ##################

        # move to 96 well plate positions
        well_loc = well1 + x_index * dx_well + y_index * dy_well+i*dx_well
        SCController.nozzle.move_to(point=well_loc + up, safe=True, wait_until_idle=True)
        # # create 25uL air gap with backing solvent
        # SCController.draw_nozzle(0.025, "mL", stay_retracted=True)
        # # draw liquid from tip
        # SCController.nozzle.extend()
        # SCController.nozzle.move_to(point=well_loc, safe=False, wait_until_idle=True)
        # SCController.draw_nozzle(0.045, "mL")

        # move to slide location
        spray_loc = slide_loc
        spray_loc.p["x"] = spray_loc.p["x"] + pattern_startx / 10
        spray_loc.p["y"] = spray_loc.p["y"] - pattern_starty / 10
        spray_loc.p["z"] = (75 - h) / -10
        SCController.nozzle.move_to(point=spray_loc, safe=True, wait_until_idle=True)
        # now at top centre of slide, begin linear pattern spray. Starts in top left of pattern
        SCController.linear_pattern_spray(len, dx, n_lines, n_passes, t, flowrate, power)
        #i = i+1

################################### RINSE PROCEDURE ########################################

    SCController.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
    # draw from h2o vial so there is now ~1.5mL in
    cavro.load_water(0, 0.5, "mL", return_after=True)
    # rinse 0.5 mL
    SCController.mist(0.5, "mL", speed=0.2, return_after=False, wait=True)
    # wipe off tip on sponge
    random_offset = SCController.random_within_circle(10)
    SCController.nozzle.move_to(point=sponge_loc + random_offset, safe=True, wait_until_idle=True)
    time.sleep(0.5)
    SCController.nozzle.move_to(point=sponge_loc + random_offset + up, safe=False, wait_until_idle=False) #change to home motors
