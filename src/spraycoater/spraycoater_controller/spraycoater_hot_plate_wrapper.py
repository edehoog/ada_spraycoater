import time

class SpraycoaterHotPlateWrapper():
    """
    Hot plate wrapper for spraycoater. Spraycoater will inherit this class for hot plate control.
    """
    is_active = False
    is_timed = False

    def __init__(self, c=None):
        """
        Save the handle to the hot plate, and make sure it is off.
        """
        if c is None:
            raise ValueError("No controller provided.")
        self.c = c
        self.stop()
        self.c.set_temp_units("C")
        self.set_auto_off(True)

    def __del__(self):
        print("Closing hot plate.")

    def test(self) -> None:
        """
        Test for sanity check of hot plate.
        THIS WILL SOUND THE HOT PLATE ALARM. CAN ONLY BE TURNED OFF BY MANUAL INTERVENTION.

        Activates the hot plate with a 25 deg setpoint, with auto-off feature ON.
        After 20 seconds, timer expires and hot plate begins to beep.
        Hot plate is then activated, with 20 deg setpoint, and stops it after 5 seconds.
        """
        print("Setting hot plate auto-off feature ON.")
        self.set_auto_off(True)
        print("is_hot_plate_busy: {}".format(self.is_busy()))
        time.sleep(2)
        temp = 25
        on_time = 20
        print("Activating hot plate at {} degrees for {} seconds.".format(temp, on_time))
        self.start(temp=temp, time=on_time)
        print("is_hot_plate_busy: {}".format(self.is_busy()))
        while self.is_busy():
            pass
        print("is_hot_plate_busy: {}".format(self.is_busy()))
        time.sleep(2)
        temp = 20
        on_time = 0
        print("Activating hot plate at {} degrees for {} seconds.".format(temp, on_time))
        self.start(temp=temp, time=on_time)
        print("is_hot_plate_busy: {}".format(self.is_busy()))
        time.sleep(5)
        print("Stopping hot plate.")
        self.stop()
        print("is_hot_plate_busy: {}".format(self.is_busy()))

    def start(self, temp=25, time=0):
        temp = str(temp).zfill(3)  # hot plate takes 3 digit temp
        self.c.set_target_temperature(temp)
        self.is_active = True
        self.set_timer(time)

    def stop(self):
        self.c.set_heater_off()
        self.is_active = False
        self.is_timed = False

    def set_ramp(self, ramp):
        """
        Set the temperature ramp rate in degrees per hour.
        """
        ramp = str(ramp).zfill(3)
        self.c.set_target_ramp(ramp)

    def get_temp(self):
        return self.c.get_plate_temperature()

    def set_timer(self, time):
        if time == 0:
            self.is_timed = False
            return
        time = str(time).zfill(6)
        if int(time[-2:]) <= 59 and int(time[-4:3]) <= 59:
            self.is_timed = True
            return self.c.set_timer(time)

    def set_auto_off(self, auto_off=True):
        self.c.set_auto_off(auto_off)

    def is_busy(self):
        """
        Checks if the hot plate is active.

        Logic path:

        If is_active is True and is_timed is True, check timer.
          if internal timer is at 0, then the hot plate is no longer active.
          otherwise the hot plate is still active.
        If is_active is True and is_timed is False, then the hot plate is active.
        If is_active is False, the hot plate is inactive.
        """
        if self.is_active:
            if self.is_timed:
                time_remaining = self.c.get_timer()
                if time_remaining == "00:00:00":
                    return False
            return True
        return False
