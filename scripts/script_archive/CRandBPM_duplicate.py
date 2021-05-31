import time
from src.spraycoater.spraycoater_controller.dicts_lists import spraycoater_maps
from src.spraycoater.spraycoater_controller.point import Point


def spray_script(SCController):
    # This script is for the spraying of Pd on Glass for figure 3 of the multiobjective optimization paper
    # The chemistry is Pd in Acac (30mg/mL) mixed with ACN

################################## PARAMETERS #####################################


    ### define PATTERN parameters ###
    spray_path = Point({  # the length of the pattern in mm
        "x": 0,
        "y": -50,
        "z": 0,
        "z1": 0,
        "z2": 0}, units="mm")
    total_increment = Point({  # the length of the pattern in mm
        "x": 24,
        "y": 0,
        "z": 0,
        "z1": 0,
        "z2": 0}, units="mm")
    width = 24
    len = 50
    # width = 24  # the width of the pattern in mm. If n_lines is 1, set to 0.
    n_lines = 2   # the number of spray lines
    n_passes = 2  # number of time the pattern repeats and passes over itself
    dx = total_increment / n_lines  # the incremental distance between each spray pass in mm
    pause = 0  # pause time between passes to allow extra time for combustion
    # pattern coordinates from the top left of the slide
    center_offsetx = 0
    pattern_startx = 12.7 - (width / 2) + center_offsetx  # half the width of the slide minus half the pattern width
    pattern_starty = 7  # distance from the top edge of the slide


    ### define SPRAY parameters ###
    volume = 25  # amount of spray deposited
    flowrate = 5 / 1000  # the flow rate of spray in mL/s
    t = volume / flowrate / n_lines / n_passes / 1000  # the amount of time sprayed per line in seconds
    h = 10  # height above sample in mm
    power = 50  # power of ultrasonic generator in PWM value (0-255). 127 = 3 Watts
    air_pressure = 20  # manual adjustment of air pressure in the nozzle in psi (as read manually by the gauge)
    # ink loading parameters
    draw_volume = 270 / 1000  # volume of ink to draw. Should be slightly more than spray volume (10uL)
    air_gap = 50 / 1000  # volume of air between backing solvent and ink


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
    well1 = spraycoater_maps["96 well plate bottom left"]
    # vial1 = spraycoater_maps["vial1"]
    vial1 = spraycoater_maps["safe_vial"]
    dx_well = Point({  # space between wells
        "x": 9}, units="mm")
    dy_well = Point({  # space between wells
        "y": 9}, units="mm")
    up = Point({  # upwards motion
        "z": 20}, units="mm")


    """ Replace with refresh_solvent()
################################### INITIALIZATION PROCEDURE ########################################
    # PLEASE NOTE: Run the load new solvent function, if you haven't already
    motors.home_all_axes()

##################################### LOAD AND SPRAY #########################################

    #for slide_loc in slide_locs:
    slide_loc = slide_locs[1]
        ############## RINSE PROCEDURE ###############

    SCController.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
    cavro.home(0)
    # draw from h2o vial so there is now ~1.5mL in
    cavro.load_solvent(0, 0.5, "mL", return_after=True)
    # rinse 0.5 mL
    SCController.mist(0.5, "mL", speed=0.2, wait=True)

    SCController.draw_nozzle(air_gap+0.05, "mL", engage_needle=False)
    SCController.mist(0.05, "mL", speed=0.01, wait=True)
    """
    # Rinse once, with 0.5mL solvent, loading nothing after the rinse.
    SCController.refresh_solvent(rinse_volume=0.5,
                                 num_rinses=1,
                                 load_volume=0,
                                 flow_rate=0.3,
                                 generator_power=50,
                                 home_motors=True)

    # Draw air gap, mist off any remaining liquid.
    SCController.draw_nozzle(air_gap+0.05, "mL", engage_needle=False)
    SCController.mist(0.05, "mL", speed=0.01, wait=True)

    ################ LOAD AND SPRAY ##################

    """ Replace with draw_from_container()
    SCController.nozzle.move_to(point=vial1 + up, safe=True, wait_until_idle=True)
    # create air gap with backing solvent
    # draw liquid from vessel using the extended needle
    SCController.nozzle.extend()
    time.sleep(2)
    SCController.nozzle.move_to(point=vial1, safe=False, wait_until_idle=True)
    SCController.draw_nozzle(draw_volume, "mL", engage_needle=False)
    SCController.nozzle.retract()
    """
    SCController.draw_from_container(container_point=vial1, draw_volume={"value": draw_volume, "unit": "mL"}, wait_time=2)

    # move to slide location
    spray_loc = slide_locs[1]
    spray_loc.p["x"] = spray_loc.p["x"] + pattern_startx / 10 # get pattern_startx in cm
    spray_loc.p["y"] = spray_loc.p["y"] - pattern_starty / 10 # get pattern_starty in cm
    spray_loc.p["z"] = (75 - h) / -10
    SCController.nozzle.move_to(point=spray_loc, safe=True, wait_until_idle=True)

    # now at top centre of slide, begin linear pattern spray. Starts in top left of pattern
    # sprayed_vol, spray_t = SCController.linear_pattern_spray(len, dx, n_lines, n_passes, t, flowrate, power, pause)
    vols, ts = SCController.multi_line_dispense(spray_path,
                                                dx,
                                                t,
                                                n_passes,
                                                n_lines,
                                                flowrate,
                                                power,
                                                pause)
    sprayed_vol = sum(vols)
    spray_t = sum(ts)

    """ Replace with refresh_solvent
    ################################### RINSE PROCEDURE ########################################
    SCController.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
    # draw from h2o vial so there is now ~1.5mL in
    cavro.home(0)
    cavro.load_solvent(0, 0.5, "mL", return_after=True)
    # rinse 0.5 mL
    SCController.mist(0.5, "mL", speed=0.2, wait=True)
    """
    SCController.refresh_solvent(rinse_volume=0.5,
                                 num_rinses=1,
                                 load_volume=0,
                                 flow_rate=0.2,
                                 generator_power=50,
                                 home_motors=False)


    ################################### LOG DATA ########################################

    # Take measurements
    nidaq = SCController._controllers["nidaq"]
    meas = nidaq.take_temp_measurement()
    substrate_temp = round(meas[1][2])

    spray_flowrate = sprayed_vol / spray_t
    distance_travelled = len * n_lines * n_passes
    requested_time = (volume / 1000)/flowrate
    nozzle_speed = distance_travelled / spray_t

    # logging.basicConfig(filename='spraycoater_log.log', encoding='utf-8', level=logging.INFO, format='%(asctime)s %(message)s', datefmt='%Y/%m/%d %I:%M:%S %p')

    print("Substrate Temperature (C): ", substrate_temp)
    print("Requested volume (uL): ", volume, " Actual Volume (uL): ", sprayed_vol*-1000)
    print("Requested time (s): ", requested_time, " Actual time (s): ",  spray_t)
    print("Requested flowrate (uL/s): ", flowrate*1000, " Actual flowrate (uL/s): ", spray_flowrate*-1000)
    print("Nozzle Speed (mm/s): ", nozzle_speed)

    motors.home_all_axes()
