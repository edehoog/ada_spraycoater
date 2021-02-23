import time
try:
    from src.spraycoater.arduino_controller import DumbHotPlate
except ModuleNotFoundError as e:
    from spraycoater.arduino_controller import DumbHotPlate

class SpraycoaterHotPlateWrapper(DumbHotPlate):
    """
    Hot plate wrapper for spraycoater. Spraycoater will inherit this class for hot plate control.
    """

    def __init__(self, arduino_controller=None, nidaq_controller=None):
        """
        Save the handle to the hot plate, and make sure it is off.
        """
        if arduino_controller is None:
            raise ValueError("arduino_controller is None.")
        if nidaq_controller is None:
            raise ValueError("nidaq_controller is None.")
        self.arduino = arduino_controller
        self.nidaq = nidaq_controller
        DumbHotPlate.__init__(self.arduino, self.nidaq)
        self.set_temp(0)

    def __del__(self):
        print("Closing hot plate.")