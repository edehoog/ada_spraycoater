from ftdi_serial import Serial
from north_devices.pumps.tecan_cavro import TecanCavro
import time

class CavroController(TecanCavro):
    """
    Class for controlling the Tecan Cavro syringe pumps, in particular the Centris line of pumps.
    Will have methods for moving relative + absolute, for both encoder counts + mL
    Based on the tecan_cavro library in north_devices.
    Uses the FTDI_serial library, doesn't need to specify COM ports.
    """

    def __init__(self, connection=None):
        print("Initialise Cavro pumps...")
        try:
            if connection is None:
                raise ValueError("No serial connection found for Cavro pump.")
            connection = connection
            # 181490 counts for total 30mm travel distance for Centris
            TecanCavro.__init__(self,
                                connection,
                                address=0,
                                syringe_volume_ml=1000,
                                counts_per_stroke=181490,
                                total_valve_positions=4)
            self.configure_pump(TecanCavro.VALVE_4_PORT)
        except Exception as e:
            print(e)
            print("No CavroController will be instantiated.")

    def home(self, *args):
        self.command_request("Z", batch=False)
        self.wait_for_ready()

    def velocity_ml_to_count(self, velocity_ml):
        velocity_counts = velocity_ml/self.syringe_volume_ml*self.counts_per_stroke
        return velocity_counts

    def move(self, *args):
        self.move_absolute_ml(500, velocity_ml=500*60)
        self.wait_for_ready()

if __name__ == "__main__":
    serial = Serial(baudrate=9600)
    cavro = CavroController(serial)
    print("Home")
    cavro.home()
    cavro.wait_for_ready()
    print("Cavro move")
    # nums = [1, 4]
    # for i in nums:
    #     print("{}".format(i))
    #     cavro.switch_valve(i)
    #     #This velocity in ml seems to be per minute.
    #     # cavro.move_absolute_ml(i*100, velocity_ml=500*60)
    #     cavro.move_absolute_ml(500, velocity_counts=cavro.velocity_ml_to_count(500))
    #     cavro.move_absolute_ml(0, velocity_counts=181490/2)
    cavro.speed(velocity_ml=500*60)
    cavro.dispense_ml(1500, from_port=1, to_port=4, velocity_counts=50000)
    # cavro.move_absolute_ml(500)
    cavro.wait_for_ready()
    print("Finished")