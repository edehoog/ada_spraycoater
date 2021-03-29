import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint
try:
    from src.spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params
except ModuleNotFoundError as e:
    from spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params

import logging

logger = logging.getLogger(__name__)

def spray_script(SCController):
    if parameters is None:
        logger.info("No sample supplied, using generic sample.")
        parameters = get_experimental_params()
        self.initialize_parameters(**get_non_experimental_params())

    """ Parameter setup """
    self.hot_plate.set_temp(parameters["combustion_temp"])

    for k, v in parameters.items():
        logger.info(f"{k}: {v}")

    # """ Start OBS recording test"""
    # base_folder = r'D:\spraycoater_video'
    # campaign_number = '7394023'
    # sample_number = '112'
    # recording_folder = os.path.join(base_folder, campaign_number,sample_number)
    # self.obs.start_recording(recording_folder=recording_folder, max_recording_time=10)

    """ Rinse """
    self.set_update_status("Pre-spray rinse")
    logger.info(f"Pre-cycle rinse, will rinse {self.num_rinses} time(s), and fill syringe with {self.solvent_load_volume:.3f}.")
    self.refresh_solvent(rinse_volume=self.rinse_volume,
                         num_rinses=self.num_rinses,
                         load_volume=self.solvent_load_volume,
                         flow_rate=self.rinse_flow_rate,
                         generator_power=self.rinse_generator_power,
                         home_motors=True)
    """ Fill air gap """
    self.set_update_status("Fill air gap")
    logger.info(f"Introducing air gap of {self.air_gap:.3f} mL.")
    self.draw_nozzle(self.air_gap, "mL", engage_needle=False)

    """ Wait for temperature to hit at least requested temperature """
    self.set_update_status("Changing temperature to setpoint")
    logger.info(f"Heating hot plate from {self.hot_plate.surface_temperature:.2f} to {parameters['combustion_temp']:.2f}.")
    self.hot_plate.enable_air_cooling = True
    self.wait_for_temp(desired_temp=parameters['combustion_temp'])
    self.hot_plate.enable_air_cooling = False

    """ Move to intermediate location, prevent collision with stuff. """
    self.set_update_status("Move to sample location")
    sample_draw_intermediate = spraycoater_points["sample_draw_intermediate"]
    self.nozzle.move_to(point=sample_draw_intermediate, safe=True, wait_until_idle=True)

    """ Draw from container """
    self.set_update_status("Draw from container")
    # sample_draw_location = Point(self.sample_draw_location)
    sample_draw_location = NozzlePoint(self.sample_draw_location)
    logger.info(f"Drawing {parameters['sample_draw_volume']:.3f} mL from {sample_draw_location}.")
    self.draw_from_container(container_point=sample_draw_location,
                             draw_volume={"value": parameters["sample_draw_volume"],
                                          "unit": "mL"},
                             wait_time=self.sample_draw_wait,
                             method=self.pierce_method)

    """ Move to intermediate location, prevent collision with stuff. """
    self.set_update_status("Move to waste")
    sample_draw_intermediate = spraycoater_points["sample_draw_intermediate"]
    self.nozzle.move_to(point=sample_draw_intermediate, safe=True, wait_until_idle=True)

    """ Get rid of droplet over waste beaker """
    waste_point = spraycoater_points["waste_beaker"]
    self.nozzle.move_to(point=waste_point, safe=True, wait_until_idle=True)
    self.nozzle.spray_on(self.rinse_generator_power)
    time.sleep(3)
    self.nozzle.spray_off()

    """ Try to spray, check for errors."""
    extra_volume = parameters["sample_draw_volume"]*0.025
    self.nozzle.spray_on(self.rinse_generator_power)
    self.cavro.set_speed(0, speed_in_ml=parameters["spray_flow_rate"])
    self.cavro.move_rel(i=0, val=-extra_volume, unit="mL")
    for i in range(10):
        errored_out = self.ard.read_generator_error()
    self.cavro.cavro_list[0].wait_for_ready()
    self.nozzle.spray_off()
    if errored_out:
        for i in range(5):
            self.nozzle.spray_on(self.rinse_generator_power)
            time.sleep(1)
            self.nozzle.spray_off()

    """ Move to slide location """
    self.set_update_status("Move to slide location")
    # Optionally offset the initial spray location, and adjust the spray height so that it is above the substrate.
    slide_loc = spraycoater_points["slide_corners"][self.slide_location_index]
    starting_point_offset = NozzlePoint(self.starting_point_offset)
    spray_height = NozzlePoint({"z": parameters["spray_height"]}, units="mm")
    # spray_height = NozzlePoint(parameters["spray_height"])
    if spray_height.in_meters().z < 0.008:
        spray_height = NozzlePoint({"z": 8, "units": "mm"})
    logger.info(f"slide_loc: {slide_loc}")
    logger.info(f"spray_height: {spray_height}")
    spray_loc = slide_loc + starting_point_offset + spray_height
    logger.info(f"spray_loc: {spray_loc}")

    logger.info(f"Moving to {slide_loc}, spraying from {spray_height} above slide.")
    self.nozzle.move_to(point=spray_loc, safe=True, wait_until_idle=True)

    """ Dispense fluid """
    self.set_update_status("Spraying")
    # if parameters["num_lines"] == 0:
    if self.path_type == 'spot':
        # Do a spot dispense
        _time = parameters["spray_volume"]/parameters["spray_flow_rate"]/parameters["num_passes"]
        vols, ts = self.spot_dispense(spray_volume=parameters["spray_volume"],
                                      spray_flow_rate=parameters["spray_flow_rate"],
                                      num_passes=parameters["num_passes"],
                                      pause_time=parameters["combustion_time"],
                                      ultrasonic_power=self.spray_generator_power
                                      )
    elif self.path_type == 'raster':
        spray_width = NozzlePoint(parameters["spray_width"])
        spray_length = NozzlePoint(parameters["spray_length"])
        increment = spray_width/parameters["num_lines"]
        _time = parameters["spray_volume"]/parameters["spray_flow_rate"]/parameters["num_lines"]/parameters["num_passes"]
        vols, ts = self.multi_line_dispense(spray_path=spray_length,
                                            inc_path=increment,
                                            _time=_time,
                                            num_passes=parameters["num_passes"],
                                            num_lines=parameters["num_lines"],
                                            dispense_rate_ml=parameters["spray_flow_rate"],
                                            ultrasonic_power=self.spray_generator_power,
                                            pause_time=parameters["combustion_time"])
    elif self.path_type == 'circle':
        cp = parameters['circle_params']
        cp['center'] = NozzlePoint(self.nozzle.get_current_point()) # use current location as center
        vols, ts = self.circle_dispense(center=cp['center'],
                                        radius=cp['radius'],
                                        num_vertices=cp['num_vertices'],
                                        num_passes=parameters["num_passes"],
                                        spray_volume=parameters["spray_volume"],
                                        spray_flow_rate=parameters["spray_flow_rate"],
                                        ultrasonic_power=self.spray_generator_power,
                                        pause_time=parameters["combustion_time"],
                                        height=spray_loc.z)
    sprayed_vol = sum(vols)
    spray_t = sum(ts)
    logger.info(f"Total sprayed volume:{abs(sprayed_vol)}")
    logger.info(f"Total spray time: {spray_t}")

    self.hot_plate.set_temp(self.min_temperature)

    """ Rinse """
    self.set_update_status("Post-cycle rinse")
    logger.info(f"Post-cycle rinse, will rinse {self.num_rinses} time(s), and fill syringe with {self.solvent_load_volume:.3f}.")
    self.refresh_solvent(rinse_volume=self.rinse_volume,
                         num_rinses=self.num_rinses,
                         load_volume=self.solvent_load_volume,
                         flow_rate=self.rinse_flow_rate,
                         generator_power=self.rinse_generator_power,
                         home_motors=False)

    logger.info(f"Returning to home position.")
    self.nozzle.move_to(point=NozzlePoint({"x": 0,
                                           "y": 0,
                                           "z": 0}, units="mm"),
                        safe=True, wait_until_idle=True)

    """ Data organisation """

    return "Spraycoated."
    # do some file saves here or something.