import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint
try:
    from src.spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params
except ModuleNotFoundError as e:
    from spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params
import logging

logger = logging.getLogger(__name__)

def spray_script(sc):
    manual_vial = NozzlePoint({ "x": 15.00,
                                "y": -237.84,
                                "z": -135.09}, units="mm")
    sc.nozzle.home()
    logger.info("Homing")
    sc.cavro.home(0)
    # sc.refresh_solvent(rinse_volume=self.rinse_volume,
    #                      num_rinses=self.num_rinses,
    #                      load_volume=self.solvent_load_volume,
    #                      flow_rate=self.rinse_flow_rate,
    #                      generator_power=self.rinse_generator_power,
    #                      home_motors=True)
    sc.draw_nozzle(.05, "mL", engage_needle=False)

    sample_draw_location = manual_vial
    draw_amount = 0.1
    dispense_rate = 0.01
    wait_time = draw_amount/dispense_rate
    logger.info("Drawing from container")
    sc.draw_from_container(container_point=sample_draw_location,
                             draw_volume={"value": draw_amount,
                                          "unit": "mL"},
                             wait_time=1,
                             method="air")

    waste_point = spraycoater_points["waste_beaker"]
    logger.info("Moving to waste point")
    sc.nozzle.move_to(point=waste_point, safe=True, wait_until_idle=True)
    iters = 5
    for j in range(iters):
        sc.cavro.set_speed(0, dispense_rate)
        sc.cavro.move_rel(i=0, val=-draw_amount/iters, unit="mL")
        sc.cavro.cavro_list[0].wait_for_ready()
        sc.nozzle.spray_on(8)
        time.sleep(1)
        sc.nozzle.spray_off()
    # sc.start_pump(dispense_rate, unit="mL")
    # _t = time.time()
    # while time.time - _t < wait_time:
    #     sc.ard.read_generator_error()
    sc.nozzle.spray_off()
    sc.nozzle.home()