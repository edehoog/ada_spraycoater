from tools.dicts_lists import cavro_ports
from spraycoater_controller.spraycoater_motion_wrapper import SpraycoaterMotionWrapper, \
                                                              coord_to_motor_position, \
                                                              motor_position_to_coord
from spraycoater_controller.point import Point
from spraycoater_controller.dicts_lists import spraycoater_maps

import time

class ComboController():
    def __init__(self, controllers):
        print("ComboController initialised.")
        self._controllers = controllers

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


