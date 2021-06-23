import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint


def spray_script(SCController):

    # this script incorporates the needle for the miru nozzle

    spray_volume = 0.3
    spray_flow_rate = 0.002
    combustion_temp = 225
    combustion_time = 10
    spray_height = 15  # in mm
    num_lines = 12
    num_passes = 10
    spray_length = NozzlePoint({'x': 0, 'y': -50}, units='mm')
    spray_width = NozzlePoint({'x': 24, 'y': 0}, units='mm')


    manual_vial = NozzlePoint({ "x": 15.00,
                                "y": -234,
                                "z": -75 - 76.6}, units="mm")

    sample_draw_location = manual_vial

    up = NozzlePoint({"z": 10}, units="mm")


    ''' Start of Script'''

    nozzle_speed = -spray_length['y']*num_lines*num_passes/(spray_volume/spray_flow_rate)
    print('Nozzle Speed: ' + str(nozzle_speed) + ' mm/s')

    SCController.hot_plate.set_temp(combustion_temp)

    # SCController.motors.home_all_axes()

    """ Rinse """
    SCController.set_update_status("Pre-spray rinse")

    rinse_volume = 0.8
    num_rinses = 3
    solvent_load_volume = 0.5
    rinse_flow_rate = 0.1
    rinse_generator_power = 50

    SCController.refresh_solvent(rinse_volume=rinse_volume,
                                 num_rinses=num_rinses,
                                 load_volume=solvent_load_volume,
                                 flow_rate=rinse_flow_rate,
                                 generator_power=rinse_generator_power,
                                 home_motors=False)

    """ Wait for temperature to hit at least requested temperature """
    SCController.set_update_status("Changing temperature to setpoint")

    SCController.wait_for_temp(desired_temp=combustion_temp)

    """ Draw from container """
    SCController.set_update_status("Draw from container")

    SCController.nozzle.move_to(point=sample_draw_location, safe=True, wait_until_idle=True)
    # air gap
    SCController.draw_nozzle(0.03, "mL", engage_needle=False)
    # input('Attach tubing to ink vial')
    # draw ink
    SCController.draw_nozzle(spray_volume+0.05,"mL", engage_needle=True)
    # input('Swap tubing to nozzle')

    """ Get rid of dead volume over waste beaker """
    waste_point = spraycoater_points["waste_beaker"] - NozzlePoint({'y': -10}, units='mm')
    SCController.nozzle.move_to(point=waste_point, safe=True, wait_until_idle=True)

    SCController.spot_dispense(0.03, 0.05)
    time.sleep(1)
    SCController.spot_dispense(0.0001, 0.001)


    """ Move to slide location """
    SCController.set_update_status("Move to slide location")
    # Optionally offset the initial spray location, and adjust the spray height so that it is above the substrate.
    slide_loc = NozzlePoint({"x": 291.35 + 43,
                             "y": -187.14,
                             "z": -68.85,
                             "z1": 0,
                             "z2": 0}, units="mm")

    spray_height = NozzlePoint({"z": spray_height - 4.5}, units="mm") # 4.5 mm is where the 0 is set to

    starting_point_offset = NozzlePoint({'x': (25-24)/2,
                                         'y': -7,
                                         'z': 0}, units='mm')

    spray_loc = slide_loc + starting_point_offset + spray_height

    #  SCController.nozzle.move_to(point=spray_loc, safe=True, wait_until_idle=True)


    """ Dispense fluid """
    SCController.set_update_status("Spraying")

    increment = spray_width/num_lines
    _time = spray_volume/spray_flow_rate/num_lines/num_passes

    for i in range(num_passes):
        SCController.nozzle.move_to(point=spray_loc, safe=True, wait_until_idle=True)

        vols, ts = SCController.multi_line_dispense(spray_path=spray_length,
                                                    inc_path=increment,
                                                    _time=_time,
                                                    num_passes=1,
                                                    num_lines=num_lines,
                                                    dispense_rate_ml=spray_flow_rate,
                                                    ultrasonic_power=50,
                                                    pause_time=0)

        SCController.nozzle.move_to(point=spray_loc + up*5, safe=False, wait_until_idle=True)
        time.sleep(combustion_time)

    sprayed_vol = sum(vols)
    spray_t = sum(ts)
    print('sprayed volume:'+str(sprayed_vol))
    print('spray time:'+str(spray_t))


    # spot dispense routine
    # starting_point_offset = NozzlePoint({'x': 25/2,
    #                                      'y': -30,
    #                                      'z': 0}, units='mm')
    #
    # spray_loc = slide_loc + starting_point_offset + spray_height
    #
    # SCController.nozzle.move_to(point=spray_loc, safe=True, wait_until_idle=True)
    #
    # SCController.spot_dispense(spray_volume, spray_flow_rate)

    """ Rinse """
    SCController.set_update_status("Post-cycle rinse")

    SCController.refresh_solvent(rinse_volume=rinse_volume,
                                 num_rinses=num_rinses,
                                 load_volume=solvent_load_volume,
                                 flow_rate=rinse_flow_rate,
                                 generator_power=rinse_generator_power,
                                 home_motors=False)

    SCController.nozzle.move_to(point=NozzlePoint({"x": 0,
                                                   "y": 0,
                                                   "z": 0}, units="mm"),
                                safe=True, wait_until_idle=True)

    #time.sleep(100)
    SCController.hot_plate.set_temp(0)