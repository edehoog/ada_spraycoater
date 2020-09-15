import time

class SpraycoaterArduinoWrapper():
    """
    Arduino wrapper for spraycoater. Spraycoater will inherit this class for arduino control.
    Keep in mind that the relays are ACTIVE LOW.
    """
    is_nozzle_extended = False
    nozzle_plunger_index = 5

    def __del__(self):
        self.retract_nozzle()

    def test_arduino(self):
        """
        Test for sanity check of Arduino.

        First extends the nozzle head.
        2 seconds later, retracts the nozzle head.
        """
        self.extend_nozzle()
        time.sleep(2)
        self.retract_nozzle()

    def init_arduino(self):
        """
        Make sure the nozzle is retracted on startup.
        """
        self.retract_nozzle()

    def extend_nozzle(self):
        """
        Actuate the relay to extend the nozzle out of its casing.
        """
        self.controllers["arduino"].set_low(self.nozzle_plunger_index)
        self.is_nozzle_extended = True

    def retract_nozzle(self):
        """
        De-activate the relay to bring the nozzle back into its casing.
        """
        self.controllers["arduino"].set_high(self.nozzle_plunger_index)
        self.is_nozzle_extended = False


