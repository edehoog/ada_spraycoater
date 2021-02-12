from types import SimpleNamespace

try:
    from src.spraycoater.tools.dicts_lists import cavro_ports as port
except ModuleNotFoundError as e:
    from spraycoater.tools.dicts_lists import cavro_ports as port


class EmulatedCavroController():
    def __init__(self):
        print("Initialising EmulatedCavroController")
        self.syringe = SimpleNamespace()
        self.syringe.ready = lambda: True
        self.syringe.syringe_volume_ml = 2.5
        self.syringe.counts_per_stroke = 181490
        self.syringe.valve_position = 1
        self.cavro_list = [self.syringe]*2
        self.speeds = [c.counts_per_stroke/5 for c in self.cavro_list]

    def home(self, *args):
        print("EmulatedCavroController::Homing")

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

    def move_abs_counts(self, id, counts, speed_in_counts=None, *args, **kwargs):
        if speed_in_counts is None:
            speed_in_counts = self.speeds[id]
        print(f"EmulatedCavroController::Moving to {counts} at speed {speed_in_counts}")

    def move_rel_counts(self, id, counts, speed_in_counts=None, *args, **kwargs):
        if speed_in_counts is None:
            speed_in_counts = self.speeds[id]
        print(f"EmulatedCavroController::Moving {counts} at speed {speed_in_counts}")

    def move_valve(self, i, valve_pos, *args):
        print("EmulatedCavroController::Switch to valve {}".format(valve_pos))
        self.syringe.valve_position = valve_pos

    def stop(self, *args):
        print("EmulatedCavroController::Stop")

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

    def set_speed(self, id, speed_in_ml=None, speed_in_counts=None):
        c = self.cavro_list[id]
        # Set the speed, and make keep track of it as an object.
        if speed_in_ml is None and speed_in_counts is None:
            raise ValueError("No speed specified in set_speed().")
        else:
            if speed_in_ml is not None:
                print("EmulatedCavroController::Set speed to {} mL/s".format(speed_in_ml))
                self.speeds[id] = self.get_in_counts(id, speed_in_ml, prev_type="mL")
            elif speed_in_counts is not None:
                print("EmulatedCavroController::Set speed to {} counts/s".format(speed_in_counts))
                self.speeds[id] = speed_in_counts

    def load_solvent(self, i, volume=0, unit="counts", return_after_draw=False):
        """
        Move valve to reservoir position, draw up requested amount of water.
        Optionally return to start position
        """
        c = self.cavro_list[i]
        volume_in_counts = self.get_in_counts(i, volume, unit)

        # save the port to return to, if requested
        if return_after_draw:
            return_pos = c.valve_position
        else:
            return_pos = None

        # move to water port
        self.move_valve(i, port["solvent"])

        # load the requested amount of water
        self.move_rel_counts(i, volume_in_counts)
        # return to original valve position if requested
        if return_pos is not None:
            self.move_valve(i, return_pos)

    def wait_for_ready(self):
        print("EmulatedCavroController::wait_for_ready()")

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
        # return to original valve position if requested
        if return_pos is not None:
            self.move_valve(i, return_pos)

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
        print(f"Flow {volume_ml} mL from port {port['water']} to {port['nozzle']}.")
        # return to original valve position if requested
        if return_pos is not None:
            self.move_valve(i, return_pos)

    def ready(self):
        return [True]*len(self.cavro_list)
