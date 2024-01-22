import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint


def spray_script(SCController):

    spray_volume = 1.9 #ml
    num_repeats = 6
    draw_volume = 1.92
    spray_flow_rate = 0.02 # ml/s
    air_flow_rate = 85 # %
    combustion_temp = 200
    combustion_time = 0
    spray_height = 15  # in mm
    num_lines = 50
    num_passes = 1
    num_rinses = 2
    min_sonicate_time = 60
    spray_length = NozzlePoint({'x': 0, 'y': -100}, units='mm')
    spray_width = NozzlePoint({'x': 100, 'y': 0}, units='mm')

    sonicator_vial = NozzlePoint({ "x": 80.00,
                                   "y": -116,
                                   "z2": -54}, units="mm")

    slide_loc = NozzlePoint({"x": 270 + 2.5,
                             "y": -141 - 2.5,
                             "z": 0,
                             "z1": 0,
                             "z2": -68.2}, units="mm")

    sample_draw_location = sonicator_vial

    spray_height = NozzlePoint({"z2": spray_height}, units="mm") # 4.5 mm is where the 0 is set to

    starting_point_offset = NozzlePoint({'x': 0,
                                         'y': 0,
                                         'z': 0}, units='mm')

    spray_loc = slide_loc + starting_point_offset + spray_height

    ''' Start of Script'''

    nozzle_speed = -spray_length['y']*num_lines*num_passes/(spray_volume/spray_flow_rate)
    print('Nozzle Speed: ' + str(nozzle_speed) + ' mm/s')

    SCController.hot_plate.set_temp(combustion_temp)
    SCController.motors.home_all_axes()
    SCController.sonicate_bath(state=True)
    initial_time = time.time()

    """ Rinse """
    SCController.set_status_update("Pre-spray rinse")

    rinse_volume = 1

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
    SCController.set_status_update("Changing temperature to setpoint")

    SCController.wait_for_temp(desired_temp=combustion_temp)

    for i in range(num_repeats):

        """ Draw from container """
        SCController.set_status_update("Draw from container")

        SCController.nozzle.move_to(point=sample_draw_location, safe=True, wait_until_idle=True)

        # wait for sonicator
        while (time.time() - initial_time) < min_sonicate_time:
            # do nothing
            a=5

        SCController.draw_nozzle(draw_volume, "mL") # check this is the right function
        SCController.sonicate_bath(state=False)

        """ Get rid of dead volume over waste beaker """
        waste_point = spraycoater_points["waste_beaker"]
        SCController.nozzle.move_to(point=waste_point, safe=True, wait_until_idle=True)

        SCController.nozzle.spray_on(rinse_generator_power)
        time.sleep(3)
        SCController.nozzle.spray_off()


        """ Move to slide location """
        SCController.set_status_update("Move to slide location")
        # Optionally offset the initial spray location, and adjust the spray height so that it is above the substrate.


        """ Dispense fluid """
        SCController.set_status_update("Spraying")

        increment = spray_width/num_lines
        _time = spray_volume/spray_flow_rate/num_lines/num_passes

        SCController.nozzle.move_to(point=spray_loc, safe=True, wait_until_idle=True)

        vols, ts = SCController.multi_line_dispense(spray_path=spray_length,
                                                    inc_path=increment,
                                                    _time=_time,
                                                    num_passes=num_passes,
                                                    num_lines=num_lines,
                                                    dispense_rate_ml=spray_flow_rate,
                                                    ultrasonic_power=50,
                                                    pause_time=combustion_time,
                                                    air_flow_rate=air_flow_rate)

        sprayed_vol = sum(vols)
        spray_t = sum(ts)
        print('sprayed volume:'+str(sprayed_vol))
        print('spray time:'+str(spray_t))

        SCController.sonicate_bath(state=True)
        initial_time = time.time()

        SCController.refresh_solvent(rinse_volume=0.5,
                                     num_rinses=1,
                                     load_volume=solvent_load_volume,
                                     flow_rate=rinse_flow_rate,
                                     generator_power=rinse_generator_power,
                                     home_motors=False)

    SCController.sonicate_bath(state=False)
    """ Rinse """

    SCController.set_status_update("Post-cycle rinse")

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
