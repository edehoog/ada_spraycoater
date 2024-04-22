import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint
import logging
logger = logging.getLogger(__name__)

def spray_script(SCController):
    num_pipette_mixes = 10
    pipette_mix_amount = 1.2
    pipette_mix_flowrate_in = 0.2
    pipette_mix_flowrate_out = 0.5
    sample_draw_location = NozzlePoint({
        "x": 439.5,
        "y": -255,
        "z": -71}, units="mm")
    starting_point_offset = NozzlePoint({'x': -58, 'y': 34, 'z': 0, 'units': 'mm'})
    slide_corner = NozzlePoint({
        "x": 327,
        "y": -186,
        "z": -68.5,
        "z1": 0,
        "z2": 0}, units="mm")

    SCController._set_status_update("Move to slide location")
    # Optionally offset the initial spray location, and adjust the spray height so that it is above the substrate.
    slide_loc = slide_corner
    starting_point_offset = NozzlePoint(starting_point_offset)
    spray_height = NozzlePoint({"z": float(20)}, units="mm")
    # spray_height = NozzlePoint(parameters["spray_height"])
    if spray_height.in_meters().z < 0.008:
        spray_height = NozzlePoint({"z": 8, "units": "mm"})
    logger.info(f"slide_loc: {slide_loc}")
    logger.info(f"spray_height: {spray_height}")
    logger.info(f"starting_point_offset: {starting_point_offset}")
    spray_loc = slide_loc + starting_point_offset + spray_height
    logger.info(f"spray_loc: {spray_loc}")

    logger.info(f"Moving to {slide_loc}, spraying from {spray_height} above slide.")
    SCController.nozzle.move_to(point=spray_loc, safe=True, wait_until_idle=True)

    # SCController.nozzle.retract()
    # SCController.refresh_solvent(rinse_volume=2.5,
    #                              num_rinses=1,
    #                              load_volume=0.2,
    #                              flow_rate=0.2,
    #                              generator_power=50,
    #                              home_motors=False)
    #
    # SCController.nozzle.move_to(point=sample_draw_location, safe=True, wait_until_idle=True)
    #
    # SCController.pipette_mix(num_pipette_mixes, pipette_mix_amount, pipette_mix_flowrate_in, pipette_mix_flowrate_out, engage_needle=True)
    # SCController.nozzle.retract()

    # SCController.draw_from_container(container_point=sample_draw_location,
    #                                     draw_volume={'value':2,'unit':"mL"},
    #                                     wait_time=0,
    #                                     method="motor",
    #                                     num_pipette_mixes = 3,
    #                                     pipette_mix_amount=1.5)
    #
    # SCController.refresh_solvent(rinse_volume=2.5,
    #                              num_rinses=1,
    #                              load_volume=0.2,
    #                              flow_rate=0.2,
    #                              generator_power=50,
    #                              home_motors=False)

    #for i in range(num_pipette_mixes):

        # print('drawing {} of {} mixes'.format(i,num_pipette_mixes))
        # SCController.draw_nozzle(pipette_mix_amount, "mL", engage_needle=False, draw_speed_mL_s=pipette_mix_flowrate)
        # print('ejecting {} of {} mixes'.format(i,num_pipette_mixes))
        # SCController.draw_nozzle(-pipette_mix_amount, "mL", engage_needle=False, draw_speed_mL_s=pipette_mix_flowrate)

        # logger.info('drawing {} of {} mixes'.format(i,num_pipette_mixes))
        # try:
        #     speed_in_counts = SCController.cavro.get_in_counts(i=0, value=pipette_mix_flowrate, prev_type="mL")
        #     SCController.cavro.move_rel(i=0, val=pipette_mix_amount, unit="mL", speed_in_counts=speed_in_counts)
        # except Exception as e:
        #     logger.info(e)
        #
        # logger.info('ejecting {} of {} mixes'.format(i,num_pipette_mixes))
        # try:
        #     speed_in_counts = SCController.cavro.get_in_counts(i=0, value=pipette_mix_flowrate, prev_type="mL")
        #     SCController.cavro.move_rel(i=0, val=pipette_mix_amount, unit="mL", speed_in_counts=speed_in_counts)
        # except Exception as e:
        #     logger.info(e)







