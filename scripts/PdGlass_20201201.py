import time
import logging
from spraycoater_controller.dicts_lists import spraycoater_maps
from spraycoater_controller.point import *

def spray_script(SCController):
    # This script is for the spraying of Pd on Nafion for the THOR team
    # The chemistry is Pd in Acac (30mg/mL) mixed with ACN

################################## PARAMETERS #####################################

    # define 96 well plate indexing (index from 0,0 in the bottom left corner)
    x_index = 1
    y_index = 2

    ### define PATTERN parameters ###
    len = 50  # the length of the pattern in mm
    width = 18  # the width of the pattern in mm. If n_lines is 1, set to 0.
    n_lines = 8   # the number of spray lines
    n_passes = 3  # number of time the pattern repeats and passes over itself
    dx = width / n_lines  # the incremental distance between each spray pass in mm
    pause = 0  # pause time between passes to allow extra time for combustion
    # pattern coordinates from the top left of the slide
    center_offsetx = 1
    pattern_startx = 12.7 - width / 2 + center_offsetx  # half the width of the slide minus half the pattern width
    pattern_starty = 7  # distance from the top edge of the slide


    ### define SPRAY parameters ###
    volume = 240  # amount of spray deposited
    flowrate = 2 / 1000  # the flow rate of spray in mL/s
    t = volume / flowrate / n_lines / n_passes / 1000  # the amount of time sprayed per line in seconds
    h = 15  # height above sample in mm
    power = 50  # power of ultrasonic generator in PWM value (0-255). 127 = 3 Watts
    air_pressure = 20  # manual adjustment of air pressure in the nozzle in psi (as read manually by the gauge)
    # ink loading parameters
    draw_volume = 135 / 1000  # volume of ink to draw. Should be slightly more than spray volume (10uL)
    air_gap = 25 / 1000  # volume of air between backing solvent and ink


    ### record any non-SprayCoater variables ###
    #substrate material = Glass
    #substrate temp
    #

##################################### SCRIPT SET UP ########################################

    # set up script
    cavro = SCController._controllers["cavro"]
    motors = SCController._controllers["motors"]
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



################################### INITIALIZATION PROCEDURE ########################################
    # PLEASE NOTE: Run the load new solvent function, if you haven't already


##################################### LOAD AND SPRAY #########################################

    #for slide_loc in slide_locs:
    slide_loc = slide_locs[1]
        ############## RINSE PROCEDURE ###############

    SCController.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
    # draw from h2o vial so there is now ~1.5mL in
    cavro.load_solvent(0, 0.5, "mL", return_after=True)
    # rinse 0.5 mL
    SCController.mist(0.5, "mL", speed=0.2, return_after=False, wait=True)
    # wipe off tip on sponge
    # random_offset = SCController.random_within_circle(10)
    # SCController.nozzle.move_to(point=sponge_loc + random_offset, safe=True, wait_until_idle=True)
    # time.sleep(0.5)
    # SCController.nozzle.move_to(point=sponge_loc + random_offset + up, safe=False, wait_until_idle=False)

    ################ LOAD AND SPRAY ##################

    # move to 96 well plate positions
    well_loc = well1 + x_index * dx_well + y_index * dy_well
    SCController.nozzle.move_to(point=well_loc + up, safe=True, wait_until_idle=True)
    # create air gap with backing solvent
    SCController.draw_nozzle(air_gap, "mL", needle=False)
    # draw liquid from vessel using the extended needle
    SCController.nozzle.extend()
    SCController.nozzle.move_to(point=well_loc, safe=False, wait_until_idle=True)
    SCController.draw_nozzle(draw_volume, "mL", needle=False)
    SCController.nozzle.retract()

    # double pickup
    well2_loc = well1 + (x_index+0) * dx_well + (y_index+1) * dy_well
    SCController.nozzle.move_to(point=well2_loc + up, safe=True, wait_until_idle=True)
    SCController.nozzle.extend()
    SCController.nozzle.move_to(point=well2_loc, safe=False, wait_until_idle=True)
    SCController.draw_nozzle(-0.01, "mL", needle=False)
    SCController.draw_nozzle(draw_volume+0.01, "mL", needle=False)
    SCController.nozzle.retract()
    #
    # # triple pickup
    # well3_loc = well1 + (x_index+2) * dx_well + y_index * dy_well
    # SCController.nozzle.move_to(point=well3_loc + up, safe=True, wait_until_idle=True)
    # SCController.nozzle.extend()
    # SCController.nozzle.move_to(point=well3_loc, safe=False, wait_until_idle=True)
    # SCController.draw_nozzle(draw_volume, "mL", needle=False)
    # SCController.nozzle.retract()

    # move to slide location
    spray_loc = slide_loc
    spray_loc.p["x"] = spray_loc.p["x"] + pattern_startx / 10
    spray_loc.p["y"] = spray_loc.p["y"] - pattern_starty / 10
    spray_loc.p["z"] = (75 - h) / -10
    SCController.nozzle.move_to(point=spray_loc, safe=True, wait_until_idle=True)

    # now at top centre of slide, begin linear pattern spray. Starts in top left of pattern
    sprayed_vol, spray_t = SCController.linear_pattern_spray(len, dx, n_lines, n_passes, t, flowrate, power, pause)

################################### RINSE PROCEDURE ########################################

    SCController.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
    # draw from h2o vial so there is now ~1.5mL in
    cavro.load_solvent(0, 0.5, "mL", return_after=True)
    # rinse 0.5 mL
    SCController.mist(0.5, "mL", speed=0.2, return_after=False, wait=True)

################################### LOG DATA ########################################

    #Take measurements
    nidaq = SCController._controllers["nidaq"]
    meas = nidaq.take_temp_measurement()
    substrate_temp = round(meas[1][0])

    spray_flowrate = sprayed_vol / spray_t
    distance_travelled = len*n_lines*n_passes
    requested_time = flowrate / (volume/1000)
    nozzle_speed = distance_travelled / requested_time

    # logging.basicConfig(filename='spraycoater_log.log', encoding='utf-8', level=logging.INFO, format='%(asctime)s %(message)s', datefmt='%Y/%m/%d %I:%M:%S %p')

    print("Substrate Temperature (C): %d", substrate_temp)
    print("Requested volume: %d. Actual Volume: %d.", (volume, sprayed_vol))
    print("Requested Time: %d. Actual Time: %d.", (requested_time, spray_t))
    print("Requested volume: %d. Actual Volume: %d.", (flowrate, spray_flowrate))
    print("Nozzle Speed: %d", nozzle_speed)

    motors.home_all_axes()
