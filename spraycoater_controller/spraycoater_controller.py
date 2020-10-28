import time
from tools.dicts_lists import cavro_ports
from .spraycoater_motion_wrapper import SpraycoaterMotionWrapper
from .spraycoater_arduino_wrapper import SpraycoaterArduinoWrapper
from .spraycoater_nozzle_wrapper import SpraycoaterNozzleWrapper
from .spraycoater_hot_plate_wrapper import SpraycoaterHotPlateWrapper
from .point import Point
# from central_controller import CentralController
from .dicts_lists import spraycoater_maps


class SpraycoaterController():
    """
    Controller for the Spraycoater. Don't worry about multi-threading, just make use of the is_busy signals to
    coordinate movements and actions.
    """
    def __init__(self, controllers):
        self._controllers = controllers
        self.init_nozzle()

    # def __del__(self):
    #     print("Cleaning up spraycoater.")
    #     if self.nozzle:
    #         self.nozzle.retract()
    #         self.nozzle.home(wait_until_idle=True)
    #     if self.hot_plate:
    #         self.hot_plate.stop()

    def drop_and_extend(self, drop_len, drop_unit):
        m = self._controllers["motors"]
        ard = self._controllers["arduino"]
        p = Point({"x": 0, "y": 0, "z": 0, "z1": 0, "z2": -float(drop_len)}, units=drop_unit)
        self.nozzle.move_by(p, safe=True)
        # print(drop_len, drop_unit)
        self.nozzle.extend()
        # self.move_by(p, safe=True)
        # m.move_relative(self, id, distance, units, wait_until_idle=False)


    def draw_nozzle(self, volume, volume_unit, return_after=False):
        pump = self._controllers["cavro"]
        ard = self._controllers["arduino"]
        # save the port to return to, if requested
        if return_after:
            return_pos = pump.cavro_list[0].valve_position
        else:
            return_pos = None
        # move pump to nozzle port.
        pump.move_valve(i=0,
                        valve_pos=cavro_ports["nozzle"])
        # extend nozzle.
        ard.set_low(id=1)
        time.sleep(0.1)
        # fill syringe with requested volume
        try:
            pump.move_rel(i=0, val=volume, unit=volume_unit)
        except Exception as e:
            print(e)
        # retract nozzle.
        ard.set_high(id=1)
        # return to original valve position if requested
        if return_pos is not None:
            pump.move_valve(i=0,
                            valve_pos=return_pos)

    def mist(self, volume, volume_unit, return_after=False):
        pump = self._controllers["cavro"]
        ard = self._controllers["arduino"]
        # save the port to return to, if requested
        if return_after:
            return_pos = pump.cavro_list[0].valve_position
        else:
            return_pos = None
        # move pump to nozzle port.
        pump.move_valve(i=0,
                        valve_pos=cavro_ports["nozzle"])
        time.sleep(0.1)
        #Activate trigger
        ard.set_low(id=2)
        ard.set_pwm(id=2, pwm_val=255/10)
        # Attempt to expel requested volume
        try:
            pump.move_rel(i=0, val=-volume, unit=volume_unit)
            # pump.wait_for_ready()
        except Exception as e:
            print(e)
        #Deactivate trigger
        ard.set_high(id=2)
        #Backdraw so we don't start leaking water,
        try:
            pump.move_rel(i=0, val=0.0025, unit="mL")
            # pump.wait_for_ready()
        except Exception as e:
            print(e)

        # return to original valve position if requested
        if return_pos is not None:
            pump.move_valve(i=0,
                            valve_pos=return_pos)

    def init_nozzle(self):
        """
        The nozzle requires the arduino to be present.
        Check if the arduino has already been initialized.
        If it hasn't, initialise it.
        """
        try:
            if "arduino" not in self._controllers:
                raise ValueError("No arduino controller provided to spraycoater_controller")
            if "motors" not in self._controllers:
                raise ValueError("No motor controller provided to spraycoater_controller")
            self.nozzle = SpraycoaterNozzleWrapper(self._controllers["arduino"], self._controllers["motors"])
        except Exception as e:
            print(e)

    def move_to_slide(self, id):
        p = spraycoater_maps["slide_locations"][id]
        self.nozzle.move_to(point=p, safe=True)
    #
    # def init_hot_plate(self):
    #     """
    #     Initialise and connect to the HP60, and create a handler for the wrapper so we can use wrapped functions.
    #     """
    #     if "hot_plate" not in self.controllers:
    #         CentralController.init_hot_plate(self)
    #     self.hot_plate = SpraycoaterHotPlateWrapper(self.controllers["hot_plate"])

    # def test_tecan(self):
    #     cavro = self.controllers["cavro"]
    #     cavro.home(0)
    #
    #     s = cavro.cavro_list[0]
    #     print("Hi")
    #     cavro.cavro_list[0].move_absolute_counts(cavro.get_in_counts(s, 100, "%"), velocity_counts=cavro.get_in_counts(0, 20, "%"), wait=True)
    #     cavro.cavro_list[0].move_absolute_counts(cavro.get_in_counts(s, 0, "%"), velocity_counts=cavro.get_in_counts(0, 50, "%"), wait=True)
    #     print("Hi")
    #     for i in range(5):
    #         cavro.cavro_list[0].move_absolute_counts(cavro.get_in_counts(s, (i+1)*10, "%"), velocity_counts=cavro.get_in_counts(0, (i+1)*10, "%"), wait=True)
    #         cavro.cavro_list[0].move_absolute_counts(cavro.get_in_counts(s, 0, "%"), velocity_counts=cavro.get_in_counts(0, (i+1)*10, "%"), wait=True)
    #
    # def test_array(self) -> None:
    #     """
    #     1. Move to p0 + offset
    #     2. Move to p1 + offset
    #     """
    #
    #     # p0 = Point({"x": 50, "y": -50, "z": -75, "z1": -100, "z2": -100}, units="mm")
    #     # p1 = Point({"x": 100, "y": -100, "z": -75, "z1": -100, "z2": -100}, units="mm")
    #     cavro = self.controllers["cavro"]
    #
    #     for slide_loc in spraycoater_maps["slide_locations"]:
    #         p0 = slide_loc
    #         line_travel = Point({"x": 5}, units="cm")
    #         iter_offset = Point({"y": 2}, units="cm")
    #
    #         # self.nozzle.move_by(Point({"x": 400, "y": -200, "z": -60, "z1": -75, "z2": -75}, units="mm"), safe=True)
    #         # print(p0)
    #         self.nozzle.move_to(point=p0, safe=True)
    #
    #         self.nozzle.extend()
    #         for i in range(5):
    #             direction = (-1)**i
    #             # p0_offset = p0 + i*iter_offset
    #             if i > 0:
    #                 self.nozzle.move_by(point=iter_offset, safe=False, wait_until_idle=True)
    #             self.nozzle.move_by(point=direction*line_travel, safe=False, wait_until_idle=False)
    #             cavro.cavro_list[0].move_abs_counts(cavro.get_in_counts(100, "%"), velocity_counts=cavro.get_in_counts(10, "%"))
    #             self.nozzle.wait_until_idle()
    #             cavro.cavro_list[0].move_abs_counts(cavro.get_in_counts(0, "%"), velocity_counts=cavro.get_in_counts(50, "%"), wait=True)
    #
    #
    #         self.nozzle.retract()
    #
    #     self.nozzle.move_to(Point(), safe=True)
