from tools.dicts_lists import cavro_ports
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
                        valve_pos=cavro_ports["NOZZLE"])

        # extend nozzle.
        ard.set_low(id=1)
        time.sleep(0.1)

        # fill syringe with requested volume
        try:
            pump.move_rel(i=0, val=volume, unit=volume_unit)
        except Exception as e:
            print(e)

        # extend nozzle.
        ard.set_high(id=1)

        # return to original valve position if requested
        if return_pos is not None:
            pump.move_valve(i=0,
                            valve_pos=return_pos)
