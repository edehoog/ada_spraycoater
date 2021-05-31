import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint


def spray_script(SCController):

    spray_volume = 0.1
    spray_flow_rate = 0.005
    combustion_temp = 22
    combustion_time = 0
    spray_height = 15  # in mm
    num_lines = 2
    num_passes = 2
    spray_length = {'x': 0, 'y': -30, 'units':'mm'}
    spray_width = {'x': 18, 'y': 0, 'units':'mm'}
    sample_draw_volume = 0.11

    manual_vial = NozzlePoint({ "x": 15.00,
                                "y": -237.84,
                                "z": -135.09}, units="mm")

    sample_draw_location = manual_vial
    starting_point_offset = NozzlePoint({'x': 12.5,
                                         'y': -30,
                                         'z': 0}, units='mm')

    ''' Start of Script'''

    SCController.hot_plate.set_temp(combustion_temp)

    # SCController.motors.home_all_axes()

    """ Rinse """
    SCController.set_update_status("Pre-spray rinse")

    rinse_volume = 0.5
    num_rinses = 3
    solvent_load_volume = 0.5
    rinse_flow_rate = 0.3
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

    SCController.draw_from_container(container_point=sample_draw_location,
                                     draw_volume={"value": sample_draw_volume,
                                                  "unit": "mL"},
                                     wait_time=1)

    """ Get rid of droplet over waste beaker """
    waste_point = spraycoater_points["waste_beaker"]
    SCController.nozzle.move_to(point=waste_point, safe=True, wait_until_idle=True)
    SCController.nozzle.spray_on(rinse_generator_power)
    time.sleep(3)
    SCController.nozzle.spray_off()


    """ Move to slide location """
    SCController.set_update_status("Move to slide location")
    # Optionally offset the initial spray location, and adjust the spray height so that it is above the substrate.
    slide_loc = NozzlePoint({"x": 291.35 + 40,
                             "y": -188.14,
                             "z": -68.85,
                             "z1": 0,
                             "z2": 0}, units="mm")
    spray_height = NozzlePoint({"z": spray_height}, units="mm")

    spray_loc = slide_loc + starting_point_offset + spray_height

    SCController.nozzle.move_to(point=spray_loc, safe=True, wait_until_idle=True)

    """ Dispense fluid """
    SCController.set_update_status("Spraying")

    increment = spray_width['x']/num_lines
    _time = spray_volume/spray_flow_rate/num_lines/num_passes
    vols, ts = SCController.multi_line_dispense(spray_path=spray_length,
                                                inc_path=increment,
                                                _time=_time,
                                                num_passes=num_passes,
                                                num_lines=num_lines,
                                                dispense_rate_ml=spray_flow_rate,
                                                ultrasonic_power=50,
                                                pause_time=combustion_time)

    sprayed_vol = sum(vols)
    spray_t = sum(ts)
    print('sprayed volume:'+str(sprayed_vol))
    print('spray time:'+str(spray_t))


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
