from ftdi_serial import Serial
from north_devices.pumps.tecan_cavro import TecanCavro
from .tecan_cavro_centris import TecanCavroCentris
import time
from tools.dicts_lists import cavro_ports as port


# TODO: shutdown sequence
class CavroController():
    """
    Class for controlling the Tecan Cavro syringe pumps, in particular the Centris line of pumps.
    Will have methods for moving relative + absolute, for both encoder counts + mL
    Based on the tecan_cavro library in north_devices.
    Uses the FTDI_serial library, doesn't need to specify COM ports.
    """

    def __init__(self, connection=None):
        print("Initialise Cavro pumps...")
        self.cavro_list = []
        try:
            if connection is None:
                raise ValueError("No serial connection found for Cavro pump.")
            # 181490 counts for total 30mm travel distance for Centris
            # self.cavro_list.append(TecanCavro(
            self.cavro_list.append(TecanCavroCentris(
                    connection,
                                address=0,
                                # syringe_volume_ml=1000,
                                syringe_volume_ml=2.5,
                                counts_per_stroke=181490,
                                # counts_per_stroke=3000,
                                total_valve_positions=3))
                                # total_valve_positions=4))
            # self.cavro_list[0].configure_pump(TecanCavro.VALVE_4_PORT)
            # self.cavro_list[0].configure_pump(TecanCavro.VALVE_3_PORT_DIST)
            self.cavro_list[0].configure_pump(11)
            self.speeds = [c.counts_per_stroke/5 for c in self.cavro_list]
        except Exception as e:
            print(e)
            print("No CavroController will be instantiated.")

    def set_speed(self, id, speed_in_ml=None, speed_in_counts=None):
        c = self.cavro_list[id]
        # Set the speed, and make keep track of it as an object.
        if speed_in_ml is None and speed_in_counts is None:
            raise ValueError("No speed specified in set_speed().")
        else:
            if speed_in_ml is not None:
                c.speed(velocity_ml=speed_in_ml)
                self.speeds[id] = self.get_in_counts(id, speed_in_ml, prev_type="mL")
            elif speed_in_counts is not None:
                c.speed(velocity_counts=speed_in_counts)
                self.speeds[id] = speed_in_counts

    def home(self, i, *args):
        self.cavro_list[i].home()
        # self.cavro_list[i].command_request("Z", batch=False)
        # self.cavro_list[i].wait_for_ready()

    # def velocity_ml_to_count(self, velocity_ml):
    #     c = self.cavro_list[0]
    #     velocity_counts = velocity_ml/c.syringe_volume_ml*c.counts_per_stroke
    #     return velocity_counts


    #### These methods are mostly for GUI use.
    #### When running headless, try to use the library's functions for more freedom.

    def move_abs(self, i=0, val=0, unit=None, speed_in_counts=None, *args, **kwargs):
        if unit is None:
            raise ValueError("move_abs() requires a unit.")
        val_counts = self.get_in_counts(i, val, unit)
        self.move_abs_counts(i, val_counts, speed_in_counts, **kwargs)

    def move_rel(self, i=0, val=0, unit=None, speed_in_counts=None, *args, **kwargs):
        if unit is None:
            raise ValueError("move_rel() requires a unit.")
        val_counts = self.get_in_counts(i, val, unit)
        self.move_rel_counts(i, val_counts, speed_in_counts, **kwargs)

    def move_rel_counts(self, i, d_counts, speed_in_counts=None, *args, **kwargs):
        c = self.cavro_list[i]
        if speed_in_counts is None:
            speed_in_counts = self.speeds[i]
        c.move_relative_counts(d_counts, velocity_counts=speed_in_counts, **kwargs)

    def move_abs_counts(self, i, d_counts, speed_in_counts=None, *args, **kwargs):
        if speed_in_counts is None:
            speed_in_counts = self.speeds[i]
        c = self.cavro_list[i]
        c.move_absolute_counts(d_counts, velocity_counts=speed_in_counts, **kwargs)

    def stop(self, i, *args):
        c = self.cavro_list[i]
        c.halt()

    def move_valve(self, i, valve_pos, *args):
        c = self.cavro_list[i]
        c.switch_valve(valve_pos)

    def get_in_counts(self, i, value=0, prev_type="mL"):
        """
        Translates from mL or % to counts.
        """
        c = self.cavro_list[i]
        if prev_type == "counts":
            return value
        elif prev_type == "mL":
            val_counts = value / c.syringe_volume_ml * c.counts_per_stroke
            return val_counts
        elif prev_type == "uL":
            val_counts = value / c.syringe_volume_ml * c.counts_per_stroke / 1000
            return val_counts
        elif prev_type == "%":
            val_counts = value/100*c.counts_per_stroke
            return val_counts

    def get_in_ml(self, i, value=0, prev_type="mL"):
        """
        Translates from from other units to mL.
        """
        c = self.cavro_list[i]
        if prev_type == "mL":
            return value
        elif prev_type == "counts":
            val_counts = value / c.counts_per_stroke * c.syringe_volume_ml
            return
        elif prev_type == "uL":
            val_counts = value / 1000
            return val_counts
        elif prev_type == "%":
            val_counts = value/100*c.syringe_volume_ml
            return val_counts

    def load_water(self, i, volume=0, unit="counts", speed=0.3, return_after=False):
        """
        Move valve to water reservoir position, load a specified amount of water.
        Optionally return to start position
        """
        c = self.cavro_list[i]
        self.set_speed(0, speed_in_ml=speed)
        volume_in_counts = self.get_in_counts(i, volume, unit)
        # save the port to return to, if requested
        if return_after:
            return_pos = c.valve_position
        else:
            return_pos = None
        # print(return_pos)
        # move to water port
        self.move_valve(i, port["water"])
        # load the requested amount of water
        self.move_rel_counts(i, volume_in_counts)
        c.wait_for_ready()
        # return to original valve position if requested
        if return_pos is not None:
            self.move_valve(i, return_pos)

    def purge_to_waste(self, i, return_after=False):
        """
        Move valve to waste position, expel all.
        Optionally return to start position
        """
        c = self.cavro_list[i]
        # save the port to return to, if requested
        if return_after:
            return_pos = c.valve_position
        else:
            return_pos = None
        # move to waste port
        self.move_valve(i, port["waste"])
        # purge all
        self.move_abs_counts(i, 0)
        c.wait_for_ready()
        # return to original valve position if requested
        if return_pos is not None:
            self.move_valve(i, return_pos)

    def wait_for_ready(self):
        for c in self.cavro_list:
            c.wait_for_ready()

    def rinse(self, i, volume, volume_unit, return_after=False):
        """
        Draw from reservoir and eject out of nozzle.
        Optinally return to start position.
        """
        c = self.cavro_list[i]
        volume_ml = self.get_in_ml(i, volume, volume_unit)
        # save the port to return to, if requested
        if return_after:
            return_pos = c.valve_position
        else:
            return_pos = None
        # use TecanCavro.dispense_ml method. Will perform multi-cycle if needed.
        c.dispense_ml(volume_ml=volume_ml, from_port=port["water"], to_port=port["nozzle"])
        c.wait_for_ready()
        # return to original valve position if requested
        if return_pos is not None:
            self.move_valve(i, return_pos)

if __name__ == "__main__":
    serial = Serial(baudrate=9600)
    cavro = CavroController(serial)
    print("Home")
    c = cavro.cavro_list[0]
    cavro.home(0)
    c.wait_for_ready()
    print("Cavro move")
    # nums = [1, 4]
    # for i in nums:
    #     print("{}".format(i))
    #     cavro.switch_valve(i)
    #     #This velocity in ml seems to be per minute.
    #     # cavro.move_absolute_ml(i*100, velocity_ml=500*60)
    #     cavro.move_absolute_ml(500, velocity_counts=cavro.velocity_ml_to_count(500))
    #     cavro.move_absolute_ml(0, velocity_counts=181490/2)
    c.speed(velocity_ml=500*60)
    c.move_absolute_ml(500)
    c.move_absolute_ml(0)
    c.move_absolute_ml(500, velocity_counts=c.counts_per_stroke/2)
    c.move_absolute_ml(0, velocity_counts=c.counts_per_stroke/2)
    c.move_absolute_counts(c.counts_per_stroke/2)
    c.move_absolute_counts(0)
    c.move_absolute_counts(c.counts_per_stroke/2, velocity_counts=c.counts_per_stroke/2)
    c.move_absolute_counts(0, velocity_counts=c.counts_per_stroke/2)
    c.move_absolute_counts(c.counts_per_stroke/2, velocity_ml=500)
    c.move_absolute_counts(0, velocity_ml=500*60)
    # c.dispense_ml(1500, from_port=1, to_port=4, velocity_counts=50000)
    # cavro.move_absolute_ml(500)
    c.wait_for_ready()
    print("Finished")
