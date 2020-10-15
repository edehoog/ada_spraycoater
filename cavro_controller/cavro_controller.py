from ftdi_serial import Serial
from north_devices.pumps.tecan_cavro import TecanCavro
import time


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
            self.cavro_list.append(TecanCavro(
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
        except Exception as e:
            print(e)
            print("No CavroController will be instantiated.")

    def home(self, i, *args):
        self.cavro_list[i].command_request("Z", batch=False)
        self.cavro_list[i].wait_for_ready()

    def velocity_ml_to_count(self, velocity_ml):
        c = self.cavro_list[0]
        velocity_counts = velocity_ml/c.syringe_volume_ml*c.counts_per_stroke
        return velocity_counts


    #### These methods are mostly for GUI use.
    #### When running headless, try to use the library's functions for more freedon.
    def move_rel_counts(self, i, d_counts, speed_in_counts, *args):
        c = self.cavro_list[i]
        c.move_relative_counts(d_counts, velocity_counts=speed_in_counts)

    def move_abs_counts(self, i, d_counts, speed_in_counts, *args):
        c = self.cavro_list[i]
        c.move_absolute_counts(d_counts, velocity_counts=speed_in_counts)

    def stop(self, i, *args):
        c = self.cavro_list[i]
        c.halt()

    def move_valve(self, i, valve_pos, *args):
        c = self.cavro_list[i]
        c.switch_valve(valve_pos)

    def get_in_counts(self, syringe, value=0, prev_type="mL"):
        """
        Translates from mL or % to counts speed.
        """
        if prev_type == "counts":
            return value
        elif prev_type == "mL":
            val_counts = value / syringe.syringe_volume_ml * syringe.counts_per_stroke
            return val_counts
        elif prev_type == "%":
            val_counts = value/100*syringe.counts_per_stroke
            return val_counts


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