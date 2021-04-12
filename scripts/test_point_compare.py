import time
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint
import logging
logger = logging.getLogger(__name__)


def spray_script(sc):
    draw_loc = NozzlePoint({"x": 15.00, "y": -237.84 + 26.093, "z": -135.09})
    if draw_loc in spraycoater_points["manual_vials"]:
        logging.info("draw_loc found in manual_vials")
    else:
        logging.info("draw_loc not found in manual_vials")
