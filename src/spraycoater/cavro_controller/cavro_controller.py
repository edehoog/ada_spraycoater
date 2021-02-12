from ftdi_serial import Serial
from .tecan_cavro_centris import TecanCavroCentris

try:
    from src.spraycoater.tools.dicts_lists import cavro_ports as port
except ModuleNotFoundError as e:
    from spraycoater.tools.dicts_lists import cavro_ports as port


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
            self.cavro_list.append(TecanCavroCentris(
                    connection,
                                address=0,
                                syringe_volume_ml=2.5,
                                counts_per_stroke=181490,
                                total_valve_positions=3))
            self.cavro_list[0].configure_pump(11) # See Centris manual for valve codes.
            self.cavro_list.append(TecanCavroCentris(
                    connection,
                                address=1,
                                syringe_volume_ml=12.5,
                                counts_per_stroke=181490,
                                total_valve_positions=6))
            self.cavro_list[1].configure_pump(7) # See Centris manual for valve codes.
            self.speeds = [c.counts_per_stroke/5 for c in self.cavro_list]
            # Initial max speed traverses entire stroke in 1 second.
            self.max_speeds = [c.counts_per_stroke for c in self.cavro_list]
        except Exception as e:
            print(e)
            print("No CavroController will be instantiated.")

    def set_max_speed(self, speeds=None, ids=None, units=None):
        """
        ids: list of ints. Indexes of speeds to set. Optional.
        speeds: list of ints. Speed in counts.
                If ids is given, speed should be same size as ids.
                Otherwise, should be same size as self.cavro_list.
        """
        if units is None:
            raise ValueError(f"Invalid argument units. Argument received: units={units}")
        if ids and len(speeds) == len(ids):
            for i, sp in zip(ids, speeds):
                self.max_speeds[i] = self.get_in_counts(i, sp, prev_type=units)
        elif ids is None and len(speeds) == len(self.cavro_list):
            self.max_speeds = [self.get_in_counts(i, sp, prev_type=units) for i, sp in enumerate(speeds)]
        else:
            raise ValueError(f"Error in set_max_speed. Arguments received: ids={ids}, speeds={speeds}")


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
        safe_speed = min(speed_in_counts, self.max_speeds[i])
        # c.move_relative_counts(d_counts, velocity_counts=speed_in_counts, **kwargs)
        c.move_relative_counts(d_counts, velocity_counts=safe_speed, **kwargs)

    def move_abs_counts(self, i, d_counts, speed_in_counts=None, *args, **kwargs):
        if speed_in_counts is None:
            speed_in_counts = self.speeds[i]
        safe_speed = min(speed_in_counts, self.max_speeds[i])
        c = self.cavro_list[i]
        # c.move_absolute_counts(d_counts, velocity_counts=speed_in_counts, **kwargs)
        c.move_absolute_counts(d_counts, velocity_counts=safe_speed, **kwargs)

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

    def smart_load_solvent(self, i, requested_volume=0, unit="counts", speed=0.3, return_after=False):
        """
        Move valve to water reservoir position, load a specified amount of solvent.
        If more solvent than expected is currently in the syringe, purge to
        waste until correct volume loaded.
        Optionally return to start valve position
        """
        c = self.cavro_list[i]
        if return_after:
            return_pos = c.valve_position
        else:
            return_pos = None
        self.set_speed(0, speed_in_ml=speed)
        current_volume = c.volume_ml
        if requested_volume <= current_volume: # Have more than requested
            self.move_valve(i, port["waste"])
        else:
            self.move_valve(i, port["solvent"]) # Have less than requested
        # load the requested amount of solvent
        self.move_abs(i=i, val=requested_volume, unit=unit)
        c.wait_for_ready()
        # return to original valve position if requested
        if return_pos is not None:
            self.move_valve(i, return_pos)

    def load_solvent(self, i, volume=0, unit="counts", speed=0.3, return_after=False):
        """
        Move valve to water reservoir position, load a specified amount of water.
        Optionally return to start valve position
        """
        c = self.cavro_list[i]
        self.set_speed(0, speed_in_ml=speed)
        volume_in_counts = self.get_in_counts(i, volume, unit)
        # save the port to return to, if requested
        if return_after:
            return_pos = c.valve_position
        else:
            return_pos = None
        # move to water port
        self.move_valve(i, port["solvent"])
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
        c.dispense_ml(volume_ml=volume_ml, from_port=port["solvent"], to_port=port["nozzle"])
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
    c.wait_for_ready()
    print("Finished")
