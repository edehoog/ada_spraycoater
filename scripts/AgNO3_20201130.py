import time

def spray_script(SCController):
    # this script draws 100uL from 3 different 96 well plate locations and sprays it on 3 glass slides, rinsing between draws

######### PARAMETERS ###################

    # define PATTERN parameters
    len = 30  # the length of the pattern in mm
    width = 12  # the width of the pattern in mm
    num_passes = 3  # the number of spray passes
    dx = width / num_passes  # the incremental distance between each spray pass in mm

    # define SPRAY parameters
    volume = 30  # amount of spray deposited
    flowrate = 0.0015  # the flow rate of spray in mL/s
    t = volume / flowrate / num_passes / 1000  # the amount of time sprayed per pass in seconds
    h = 20  # height above sample in mm
    power = 127  # power of ultrasonic generator in PWM value (0-255). 127 = 3 Watts
    air_pressure = 4  # manual adjustment of air pressure in the nozzle in psi (as read manually by the gauge)

    # record

    # define 96 well plate indexing (index from 0,0 in the bottom left corner)
    x_index = 1
    y_index = 10
    # if run/9 <= 1:
    #     x_index = 6
    #     y_index = run-1
    # else:
    #     x_index = 7
    #     y_index = run-10

################# SCRIPT SET UP ###############################

    # set up script
    cavro = SCController._controllers["cavro"]
    slide_locs = spraycoater_maps["slide_corners"]
    rinse_loc = spraycoater_maps["sample_trays"][5]
    sponge_loc = spraycoater_maps["sponge location"]
    well1 = Point({  # H12
        "x": 98,  # column 6
        "y": -163,
        "z": -75,
        "z1": 0,
        "z2": -100}, units="mm")
    dx_well = Point({  # space between wells
        "x": 9}, units="mm")
    dy_well = Point({  # space between wells
        "y": 9}, units="mm")
    up = Point({  # upwards motion
        "z": 20}, units="mm")

    # pattern coordinates from the top left of the slide

    pattern_startx = 12.7 - width / 2  # half the width of the slide minus half the pattern width
    pattern_starty = 6

#################### RINSE PROCEDURE ########################
    # PLEASE NOTE: Run the load new solvent function, if you haven't already

    SCController.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
    # draw from h2o vial so there is now ~1.5mL in
    cavro.load_solvent(0, 0.5, "mL", return_after=True)
    # rinse 0.5 mL
    SCController.mist(0.5, "mL", speed=0.2, return_after=False, wait=True)
    # wipe off tip on sponge
    random_offset = SCController.random_within_circle(20)
    SCController.nozzle.move_to(point=sponge_loc + random_offset, safe=True, wait_until_idle=True)
    time.sleep(0.5)
    SCController.nozzle.move_to(point=sponge_loc + up, safe=False, wait_until_idle=False)

###################### LOAD AND SPRAY ##################################

    # create 25uL air gap with backing solvent

    SCController.draw_nozzle(0.025, "mL", stay_retracted=True)
    # move to 96 well plate positions
    well_loc = well1 + x_index * dx_well + y_index * dy_well
    SCController.nozzle.move_to(point=well_loc + up, safe=True, wait_until_idle=True)
    SCController.nozzle.extend()
    SCController.nozzle.move_to(point=well_loc, safe=False, wait_until_idle=True)
    SCController.draw_nozzle(0.12, "mL")

    for slide_loc in slide_locs:
        # move to slide location
        spray_loc = slide_loc
        spray_loc.p["x"] = spray_loc.p["x"] + pattern_startx / 10
        spray_loc.p["y"] = spray_loc.p["y"] - pattern_starty / 10
        spray_loc.p["z2"] = (79 - h) / -10
        print(spray_loc)
        SCController.nozzle.move_to(point=spray_loc, safe=True, wait_until_idle=True)
        # now at top centre of slide, begin dispense.
        SCController.nozzle.air_on()
        SCController.linear_pattern_spray(len, dx, num_passes, t, flowrate, power)
        SCController.nozzle.air_off()

################################### RINSE PROCEDURE ########################################

    SCController.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
    # draw from h2o vial so there is now ~1.5mL in
    cavro.load_solvent(0, 0.5, "mL", return_after=True)
    # rinse 0.5 mL
    SCController.mist(0.5, "mL", speed=0.2, return_after=False, wait=True)
    # wipe off tip on sponge
    random_offset = SCController.random_within_circle(20)
    SCController.nozzle.move_to(point=sponge_loc + random_offset, safe=True, wait_until_idle=True)
    time.sleep(0.5)
    SCController.nozzle.move_to(point=sponge_loc + up, safe=False, wait_until_idle=False)