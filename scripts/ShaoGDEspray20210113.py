import time
from spraycoater_controller.dicts_lists import spraycoater_maps
from spraycoater_controller.point import *

def spray_script(SCController):
    # This script is for the spraying of CNTs in Pyridine on carbon paper substrate taped to glass slide
    # IPA as a backing solvent
    # For the manufacturing of GDEs for the carbon team

################################## PARAMETERS #####################################

    repeats = 2

    ### define PATTERN parameters ###
    len = 50  # the length of the pattern in mm
    width = 25  # the width of the pattern in mm. If n_lines is 1, set to 0.
    n_lines = 50   # the number of spray lines
    n_passes = 2  # number of time the pattern repeats and passes over itself
    dx = width / n_lines  # the incremental distance between each spray pass in mm
    pause = 0  # pause time between passes to allow extra time for combustion
    # pattern coordinates from the top left of the slide
    center_offsetx = 0
    pattern_startx = 12.7 - width / 2 + center_offsetx  # half the width of the slide minus half the pattern width
    pattern_starty = 0  # distance from the top edge of the slide


    ### define SPRAY parameters ###
    volume = 500  # amount of spray deposited
    flowrate = 5 / 1000  # the flow rate of spray in mL/s
    t = volume / flowrate / n_lines / n_passes / 1000  # the amount of time sprayed per line in seconds
    h = 15  # height above sample in mm
    power = 50  # power of ultrasonic generator in PWM value (0-255). 127 = 3 Watts
    air_pressure = 20  # manual adjustment of air pressure in the nozzle in psi (as read manually by the gauge)
    # ink loading parameters
    draw_volume = 520 / 1000  # volume of ink to draw. Should be slightly more than spray volume (10uL)
    air_gap = 30 / 1000  # volume of air between backing solvent and ink


    ### record any non-SprayCoater variables ###
    # substrate material = Carbon paper
    # substrate temp = 80 (set dial to 100)


##################################### SCRIPT SET UP ########################################

    # set up script
    cavro = SCController._controllers["cavro"]
    motors = SCController._controllers["motors"]
    slide_locs = spraycoater_maps["slide_corners"]
    draw_loc = spraycoater_maps["sample_trays"][5]
    rinse_loc = spraycoater_maps["sample_trays"][3]
    up = Point({  # upwards motion
        "z": 20}, units="mm")



################################### INITIALIZATION PROCEDURE ########################################
    # PLEASE NOTE: Run the load new solvent function, if you haven't already


##################################### LOAD AND SPRAY #########################################

    #for slide_loc in slide_locs:
    slide_loc = slide_locs[1]
        ############## RINSE PROCEDURE ###############

    for i in range(repeats):

        SCController.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
        # draw from h2o vial so there is now ~1.5mL in
        cavro.load_solvent(0, 0.5, "mL", return_after=True)
        # rinse 0.5 mL
        SCController.mist(0.5, "mL", speed=0.2, return_after=False, wait=True, gen_power=50)

        ################ LOAD AND SPRAY ##################

        # move to draw location
        SCController.nozzle.move_to(point=draw_loc+up, safe=True, wait_until_idle=True)
        # create air gap with backing solvent
        SCController.draw_nozzle(air_gap, "mL", needle=False)
        # draw liquid from vessel using the extended needle
        SCController.nozzle.extend()
        SCController.nozzle.move_to(point=draw_loc, safe=False, wait_until_idle=True)
        SCController.draw_nozzle(draw_volume, "mL", needle=False)
        SCController.nozzle.retract()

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
    SCController.mist(0.5, "mL", speed=0.2, return_after=False, wait=True, gen_power=50)

    ################################### LOG DATA ########################################

    # Take measurements
    nidaq = SCController._controllers["nidaq"]
    meas = nidaq.take_temp_measurement()
    substrate_temp = round(meas[1][0])

    spray_flowrate = sprayed_vol / spray_t
    distance_travelled = len * n_lines * n_passes
    requested_time = (volume / 1000) / flowrate
    nozzle_speed = distance_travelled / spray_t

    # logging.basicConfig(filename='spraycoater_log.log', encoding='utf-8', level=logging.INFO, format='%(asctime)s %(message)s', datefmt='%Y/%m/%d %I:%M:%S %p')

    print("Substrate Temperature (C): ", substrate_temp)
    print("Requested volume (uL): ", volume, " Actual Volume (uL): ", sprayed_vol*-1000)
    print("Requested time (s): ", requested_time, " Actual time (s): ",  spray_t)
    print("Requested flowrate (uL/s): ", flowrate*1000, " Actual flowrate (uL/s): ", spray_flowrate*-1000)
    print("Nozzle Speed (mm/s): ", nozzle_speed)

    motors.home_all_axes()

