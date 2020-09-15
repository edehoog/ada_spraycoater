import time

class SpraycoaterHotPlateWrapper():
    """
    Hot plate wrapper for spraycoater. Spraycoater will inherit this class for hot plate control.
    """
    is_active = False
    is_timed = False

    def __del__(self):
        print("Closing hot plate.")

    def test_hot_plate(self) -> None:
        """
        Test for sanity check of hot plate.
        THIS WILL SOUND THE HOT PLATE ALARM. CAN ONLY BE TURNED OFF BY MANUAL INTERVENTION.

        Activates the hot plate with a 25 deg setpoint, with auto-off feature ON.
        After 20 seconds, timer expires and hot plate begins to beep.
        Hot plate is then activated, with 20 deg setpoint, and stops it after 5 seconds.
        """
        print("Setting hot plate auto-off feature ON.")
        self.set_hot_plate_auto_off(True)
        print("is_hot_plate_busy: {}".format(self.is_busy_hot_plate()))
        time.sleep(2)
        temp = 25
        on_time = 20
        print("Activating hot plate at {} degrees for {} seconds.".format(temp, on_time))
        self.start_hot_plate(temp=temp, time=on_time)
        print("is_hot_plate_busy: {}".format(self.is_busy_hot_plate()))
        while self.is_busy_hot_plate():
            pass
        print("is_hot_plate_busy: {}".format(self.is_busy_hot_plate()))
        time.sleep(2)
        temp = 20
        on_time = 0
        print("Activating hot plate at {} degrees for {} seconds.".format(temp, on_time))
        self.start_hot_plate(temp=temp, time=on_time)
        print("is_hot_plate_busy: {}".format(self.is_busy_hot_plate()))
        time.sleep(5)
        print("Stopping hot plate.")
        self.stop_hot_plate()
        print("is_hot_plate_busy: {}".format(self.is_busy_hot_plate()))

    def init_hot_plate(self):
        self.stop_hot_plate()
        self.controllers["hot_plate"].set_temp_units("C")
        self.set_hot_plate_auto_off(True)

    def start_hot_plate(self, temp=25, time=0):
        temp = str(temp).zfill(3)  # hot plate takes 3 digit temp
        self.controllers["hot_plate"].set_target_temperature(temp)
        self.is_active = True
        self.set_hot_plate_timer(time)

    def stop_hot_plate(self):
        self.controllers["hot_plate"].set_heater_off()
        self.is_active = False
        self.is_timed = False

    def set_hot_plate_ramp(self, ramp):
        """
        Set the temperature ramp rate in degrees per hour.
        """
        ramp = str(ramp).zfill(3)
        self.controllers["hot_plate"].set_target_ramp(ramp)

    def get_hot_plate_temp(self):
        return self.controllers["hot_plate"].get_plate_temperature()

    def set_hot_plate_timer(self, time):
        if time == 0:
            self.is_timed = False
            return
        time = str(time).zfill(6)
        if int(time[-2:]) <= 59 and int(time[-4:3]) <= 59:
            self.is_timed = True
            return self.controllers["hot_plate"].set_timer(time)

    def set_hot_plate_auto_off(self, auto_off=True):
        self.controllers["hot_plate"].set_auto_off(auto_off)

    def is_busy_hot_plate(self):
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
                time_remaining = self.controllers["hot_plate"].get_timer()
                if time_remaining == "00:00:00":
                    return False
            return True
        return False
