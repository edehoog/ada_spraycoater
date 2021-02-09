import time

class SpraycoaterArduinoWrapper():
    """
    Spraycoater will inherit this class for arduino control.
    Keep in mind that the relays are ACTIVE LOW.
    """

    def __init__(self, arduino=None):
        """
        Save the handle to the Arduino, and make sure the nozzle is retracted.
        """
        if arduino is None:
            raise ValueError("No Arduino controller provided.")
        self.arduino = arduino
        # self.arduino.setup_init()

    def set_high(self, ind):
        self.arduino.set_high(id)

    def set_low(self, ind):
        self.arduino.set_low(id)