import time
# from src.spraycoater.tools.dicts_lists import cavro_ports, \
#                               arduino_digital_device_to_id
try:
    from src.spraycoater.arduino_controller import DumbHotPlate
    from src.spraycoater.tools.create_generic_sample import get_generic_sample, get_non_experimental_params, get_experimental_params
except ModuleNotFoundError as e:
    from spraycoater.arduino_controller import DumbHotPlate
    from spraycoater.tools.create_generic_sample import get_generic_sample, get_non_experimental_params, get_experimental_params
from .spraycoater_nozzle_wrapper import SpraycoaterNozzleWrapper
from .point import Point
from .dicts_lists import spraycoater_maps, \
                         backdraw_amount, \
                         backdraw_speed, \
                         mist_speed, \
                         draw_speed, \
                         sample_tray_ids, \
                         rinse_load_volume, \
                         rinse_speed, \
                         rinse_volume

# For random_within_circle:
import random
import numpy as np
import warnings

try:
    from src.spraycoater.tools.dicts_lists import cavro_ports, \
                              arduino_digital_device_to_id
except ModuleNotFoundError as e:
    from spraycoater.tools.dicts_lists import cavro_ports, \
                              arduino_digital_device_to_id


def random_within_circle(self, radius):
    theta = random.random()*2*np.pi
    r = random.random()*radius
    return Point({"x": r*np.cos(theta), "y": np.sin(theta)}, units="mm")


class SpraycoaterController:
    """
    Controller for the Spraycoater. Don't worry about multi-threading,
    just make use of the is_busy signals to coordinate movements and actions.

    Args:
        controllers : Dict of controller objects, keyed by strings, e.g.
                            controllers["arduino"], controllers["cavro"], etc.
    Attributes:
        ard : ArduinoController object, responsible for taking care of Arduino
              actions and measurements.
        cavro : CavroController object, owns one or more TecanCavroCentris
                objects which interact with the syringe pumps.
        motors : MotorController object, owns all of the Zaber stages.
                 Responsible for moving the stage assembly.
        is_backdrawn : Boolean, to keep track of whether a cavro action
                       executed a backdraw to prevent droplet accumulation.
        nozzle : SpraycoaterNozzleWrapper object, requires access to arduino and
                 motor controllers. Abstracts away the motors and the arduino,
                 in favour of usage like nozzle.move_to(), nozzle.extend().
        last_backdraw_amount : Dictionary with "value" and "unit" representing
                               the last requested backdraw volume.
    """

    def __init__(self, controllers):
        self._controllers = controllers
        try:
            self.ard = self._controllers["arduino"]
            self.cavro = self._controllers["cavro"]
            self.motors = self._controllers["motors"]
        except Exception as e:
            raise ValueError(f"Error when trying to access \
                             arduino, cavro, and motor controllers.\n \
                             Controllers dict: {self._controllers}")
        self.init_nozzle()
        self.init_hot_plate()
        self.is_backdrawn = False
        self.last_backdraw_amount = 0

        self.sample_draw_location = None
        self.sample_draw_wait = None
        self.slide_location_index = None
        self.starting_point_offset = None
        self.spray_generator_power = None
        self.rinse_volume = None
        self.num_rinses = None
        self.solvent_load_volume = None
        self.rinse_generator_power = None
        self.rinse_flow_rate = None
        self.air_gap = None
        self.pierce_method = None
        self.min_temperature = None
        self.use_hot_plate = None
        self.use_air_blade = None

    def init_nozzle(self):
        """
        The nozzle requires the arduino to be present.
        Check if the arduino has already been initialized.
        If it hasn't, initialise it.
        """
        try:
            if "arduino" not in self._controllers:
                raise ValueError("No arduino controller provided to spraycoater_controller")
            if "motors" not in self._controllers:
                raise ValueError("No motor controller provided to spraycoater_controller")
            self.nozzle = SpraycoaterNozzleWrapper(self._controllers["arduino"], self._controllers["motors"])
        except Exception as e:
            print(e)

    def init_hot_plate(self):
        """
        The hot plate requires that the Arduino and NIDAQ controllers be present.
        """
        try:
            if "arduino" not in self._controllers:
                raise ValueError("No arduino controller provided to spraycoater_controller")
            if "nidaq" not in self._controllers:
                raise ValueError("No motor controller provided to spraycoater_controller")
            self.hot_plate = DumbHotPlate(self._controllers["arduino"], self._controllers["nidaq"])
            self.hot_plate.set_temp(0)
        except Exception as e:
            print(e)

    def initialize_parameters(self, **kwargs):
        for key, val in kwargs.items():
            setattr(self, key, val)

    def backdraw(self, amount=None, speed=None):
        """
        Performs a backdraw of a given amount.

        Args:
            amount : Dictionary with "value" and "unit" representing requested
                     backdraw volume.
            speed : Dictionary with "value" and "unit" representing requested
                    backdraw rate.
        """
        # TODO: move into pump wrapper.
        if amount is None:
            amount = backdraw_amount
        if speed is None:
            speed = backdraw_speed

        try:
            self.cavro.move_valve(i=0, valve_pos=cavro_ports["nozzle"])
            speed_in_counts = self.cavro.get_in_counts(i=0, value=speed["value"], prev_type=speed["unit"])
            self.cavro.move_rel(i=0, val=amount["value"], unit=amount["unit"], speed_in_counts=speed_in_counts)
            self.cavro.wait_for_ready()
            self.is_backdrawn = True
            self.last_backdraw_amount = amount
        except Exception as e:
            print(e)

    def unbackdraw(self):
        """
        Reverses the last backdraw that was performed.
        """
        # TODO: move into pump wrapper.
        amount = self.last_backdraw_amount
        try:
            self.cavro.move_valve(i=0, valve_pos=cavro_ports["nozzle"])
            speed_in_counts = self.cavro.get_in_counts(i=0, value=backdraw_speed["value"], prev_type=backdraw_speed["unit"])
            self.cavro.move_rel(i=0, val=-amount["value"], unit=amount["unit"], speed_in_counts=speed_in_counts)
            self.cavro.wait_for_ready()
            self.is_backdrawn = False
            self.last_backdraw_amount = 0
        except Exception as e:
            print(e)

    def backdraw_deco(func):
        """
        Decorator that undoes a backdraw before executing the decorated function,
        and then backdraws after completion.
        """
        # TODO: move into pump wrapper.
        def wrapper(self, *args, **kwargs):
            if self.is_backdrawn:
                print("Unbackdrawing")
                self.unbackdraw()
            func(self, *args, **kwargs)
            print("Backdrawing")
            self.backdraw()
        return wrapper

    def return_after_deco(func):
        """
        Decorator that returns the cavro valve to it's original position after
        executing the decorated function.
        """
        #TODO: move into pump wrapper.
        def wrapper(self, *args, **kwargs):
            return_after = kwargs.get("return_after", False)
            # save the port to return to, if requested
            if return_after:
                return_pos = self.cavro.cavro_list[0].valve_position
            func(self, *args, **kwargs)
            # return to original valve position if requested
            if return_after:
                self.cavro.move_valve(i=0, valve_pos=return_pos)
        return wrapper

    def draw_from_container(self, container_point=None, draw_volume=None, wait_time=0, method="motor"):
        """
        Draws fluid from an open-top container. E.g. vial, petri dish, well plate.
        Positions nozzle above container, extends nozzle, and drops to pierce
        any seals that may have been placed before drawing fluid.

        Args:
            container_point: Point object describing the position that places
                             the nozzle directly above the container.
            draw_volume : Dictionary with "value" and "unit" describing volume
                          to draw from the container.
            wait_time : Time in seconds to wait before performing piercing motion.
                        To give time for the nozzle to fully extend and retract.
        """
        if container_point is None:
            raise ValueError("Got 'None' for container_point")
        if draw_volume is None:
            raise ValueError("Got 'None for draw_volume'")

        # Move to location above container, extend, and drop down.
        # plus_z_buffer = spraycoater_maps["plus_z_buffer"]
        self.nozzle.move_to(point=container_point, safe=True, wait_until_idle=True)
        # self.nozzle.extend()
        # time.sleep(wait_time)
        self.nozzle_pierce(method=method, wait_time=wait_time)
        # self.nozzle.move_to(point=container_point, safe=False, wait_until_idle=True)
        #Draw the requested amount of fluid.
        self.draw_nozzle(draw_volume["value"], draw_volume["unit"])
        self.nozzle.retract()
        time.sleep(wait_time)

    def nozzle_pierce(self, method="motor", wait_time=0):
        """
        Uses the nozzle to pierce a seal for a sample. Assume current location
        is suitable for extending and drawing sample.

        Args:
            method : Either "motor" or "air".
                     If motor, the piercing action will be carried out by the motor descending on the seal.
                     If air, the piercing action will be carried out pneumatically.
            wait_time : the time to wait after the pierce in seconds.
        """
        if method == "motor":
            plus_z_buffer = spraycoater_maps["plus_z_buffer"]
            self.nozzle.move_by(point=plus_z_buffer, safe=False, wait_until_idle=True)
            self.nozzle.extend()
            time.sleep(wait_time)
            self.nozzle.move_by(point=-plus_z_buffer, safe=False, wait_until_idle=True)
        elif method == "air":
            self.nozzle.extend()
            time.sleep(wait_time)

    def sonicate_bath(self, state=True):
        if state:
            self.ard.set_pin_high(30)
        else:
            self.ard.set_pin_low(30)

    def drop_and_extend(self, drop_len, drop_unit):
        """
        Drops the nozzle by a requested amount, and extends the nozzle tip.

        Args:
            drop_len : The value of the length to drop.
            drop_unit : The unit of the length to drop.
        """
        # TODO: move into nozzle wrapper.
        # ard = self._controllers["arduino"]
        p = Point({"x": 0, "y": 0, "z": 0, "z1": 0, "z2": -float(drop_len)}, units=drop_unit)
        self.nozzle.move_by(p, safe=True)
        self.nozzle.extend()

    def draw_nozzle(self, volume, volume_unit, engage_needle=True):
        """
        Draws a requested amount of fluid from from the nozzle.

        Args:
            volume : The value of the volume to draw.
            volume_unit : The unit of the volume to draw.
            engage_needle : Whether to extend and retract the needle. Can draw
                            without extending needle when drawing air, for example.

        Returns:
            The volume drawn as reported by the Tecan pump, in mL.
        """
        # ard = self._controllers["arduino"]
        self.cavro.move_valve(i=0,
                        valve_pos=cavro_ports["nozzle"])

        if engage_needle:
            self.nozzle.extend()
            time.sleep(0.1)

        # fill syringe with requested volume
        prev_volume = self.cavro.cavro_list[0].volume_ml
        try:
            speed_in_counts = self.cavro.get_in_counts(i=0, value=draw_speed["value"], prev_type=draw_speed["unit"])
            self.cavro.move_rel(i=0, val=volume, unit=volume_unit, speed_in_counts=speed_in_counts)
        except Exception as e:
            print(e)

        if engage_needle:
            self.nozzle.retract()

        return self.cavro.cavro_list[0].volume_ml - prev_volume

    #@return_after_deco
    #@backdraw_deco
    def mist(self, volume, volume_unit, speed=0.1, generator_power=50, wait=True):
        """
        Begins misting a volume of liquid at the requested flow rate.

        Args:
            volume : The value of the volume to draw.
            volume_unit : The unit of the volume to draw.
            speed : Liquid flow rate, in mL/s
            generator_power : The power to set the generator to, in percent.
            wait: if True, makes cavro movement blocking. Otherwise, cavro
                  movement is non-blocking.
        """

        #speed in mL/s
        # ard = self._controllers["arduino"]
        # move pump to nozzle port.
        self.cavro.move_valve(i=0,
                        valve_pos=cavro_ports["nozzle"])
        time.sleep(0.1)

        #Activate trigger
        self.nozzle.trigger_on()
        self.nozzle.set_generator_power(type="%", power=generator_power)

        self.cavro.set_speed(0, speed_in_ml=speed)
        # Attempt to expel requested volume
        try:
            self.cavro.move_rel(i=0, val=-volume, unit=volume_unit, wait=wait)
        except Exception as e:
            print(e)
        #Deactivate trigger
        self.nozzle.trigger_off()

    def start_spray(self, speed=None, unit="mL", generator_power=50):
        """
        Begins spraying with a given pump speed. Mostly used with controller.

        Args:
            speed : The value of the speed to move the syringe pump at.
            unit : The unit of the speed to move the syringe pump at.
            power: The applied generator power in percent.
        """
        # ard = self._controllers["arduino"]
        if speed is None:
            mist_speed_counts = self.cavro.get_in_counts(i=0, value=mist_speed["value"], prev_type=mist_speed["unit"])
        else:
            mist_speed_counts = self.cavro.get_in_counts(i=0, value=speed, prev_type=unit)

        self.cavro.move_valve(i=0,
                        valve_pos=cavro_ports["nozzle"])

        # Activate trigger
        self.nozzle.spray_on(power=generator_power, type="%")
        # self.nozzle.trigger_on()
        # self.nozzle.set_generator_power(power, type="%")
        time.sleep(0.1)

        # Start pump
        try:
            self.cavro.move_abs(i=0, val=0, unit="mL", speed_in_counts=mist_speed_counts, wait=False)
        except Exception as e:
            print(e)

    def start_pump(self, speed=None, unit="mL"):
        """
        Start pumping syringe pump out at specifed speed.

        Args:
            speed : The value of the speed to dispense at.
            unit : The unit of the speed to dispense at.
        """        # TODO: move into pump wrapper
        # ard = self._controllers["arduino"]
        if speed is None:
            mist_speed_counts = self.cavro.get_in_counts(i=0, value=mist_speed["value"], prev_type=mist_speed["unit"])
        else:
            mist_speed_counts = self.cavro.get_in_counts(i=0, value=speed, prev_type=unit)

        self.cavro.move_valve(i=0,
                        valve_pos=cavro_ports["nozzle"])

        time.sleep(0.1)

        try:
            self.cavro.move_abs(i=0, val=0, unit="mL", speed_in_counts=mist_speed_counts, wait=False)
            # print("vel in counts:", self.cavro.cavro_list[0].velocity_counts)
        except Exception as e:
            print(e)

    def stop_spray(self):
        """
        Stops the spray, by stopping the syringe pump and turning off the
        atomizer.
        """
        self.cavro.stop(0)
        self.nozzle.spray_off()

    def stop_pump(self):
        """
        Stops the pump.
        """ # Move into pump wrapper
        self.cavro.stop(0)

    def move_to_slide(self, id):
        """
        Move to a slide, given the slide ID.

        Args:
            id : the index of the slide to move towards.
        """ # TODO: move to nozzle wrapper?
        p = spraycoater_maps["slide_locations"][id]
        self.nozzle.move_to(point=p, safe=True)

    def move_to_tray(self, id):
        """
        Move to a slide, given the tray ID.

        Args:
            id : the index of the tray to move towards.
        """ # TODO: move to nozzle wrapper?
        p = spraycoater_maps["sample_trays"][id]
        self.nozzle.move_to(point=p, safe=True)

    def draw_sample(self, id=1, volume=0, volume_unit="mL"):
        """
        Move to a sample tray, and draw the requested volume.

        Args:
            id : the index of the sample tray to move towards.
            volume: The value of the volume to draw.
            volume_unit: The unit of the volume to draw.

        Returns:
            The volume drawn as reported by the Tecan pump, in mL.
        """ # TODO: move to nozzle wrapper?
        slide_locs = spraycoater_maps["slide_locations"]
        sample_trays = spraycoater_maps["sample_trays"]
        if id not in sample_trays.keys():
            raise ValueError(f"Sample ID should be one of {sample_trays.keys()}.")
        else:
            # move to the sample tray
            sample_loc = sample_trays[id]
            self.nozzle.move_to(point=sample_loc, safe=True, wait_until_idle=True)
            # draw some amount of sample
            prev_volume = self.cavro.cavro_list[0].volume_ml
            self.draw_nozzle(volume, volume_unit, return_after=False)
            # valve should be at nozzle, backdraw.
            actual_draw_volume = self.cavro.cavro_list[0].volume_ml - prev_volume
            self.backdraw()
            return actual_draw_volume

    # @backdraw_deco
    def dispense_to_slide(self, id, volume, volume_unit):
        """
        Dispense a certain volume to slide by id, with id = [0 .. 2]
        No movement during dispense.

        Args:
            id : the index of the slide to dispense on.
            volume: The value of the volume to draw.
            volume_unit: The unit of the volume to draw.

        Returns:
            The volume dispensed as reported by the Tecan pump, in mL.
        """ # TODO: move to nozzle wrapper?
        slide_locs = spraycoater_maps["slide_locations"]
        loc = slide_locs[id]
        self.nozzle.move_to(point=loc, safe=True, wait_until_idle=True)
        prev_volume = self.cavro.cavro_list[0].volume_ml
        self.mist(volume, volume_unit, return_after=False)
        return prev_volume - self.cavro.cavro_list[0].volume_ml

    # @backdraw_deco
    def dispense_and_move(self, path, _time=1, dispense_rate=None, unit="mL"):
        """
        Relative move during dispense, given a path, time to complete movement,
        and dispense rate.
        Will begin dispense at the current nozzle position.

        Args:
            path : A Point describing the spray path that the nozzle will
                   traverse.
            _time : The time that the traversal will take.
            dispense_rate : The value of the rate to dispense fluid.
            unit : The unit of the rate to dispense fluid.

        Returns:
            [volume, time] where volume is the dispensed volume in mL, and
            pump_time is an estimate of the dispense duration in seconds.
        """ # TODO: move to nozzle wrapper?
        # Set motor speeds.
        axis_order = spraycoater_maps["axis_order"]
        axes = ["x", "y"]
        prev_speed_units = self.motors.get_units()
        prev_speeds = self.motors.get_speeds()
        for ax in axes:
            if path[ax] != 0:
                self.motors.set_speed(id=spraycoater_maps["axis_order"][ax],
                                      speed=abs(path[ax])/_time,
                                      unit=path.units)

        # Start dispense.
        prev_volume = self.cavro.cavro_list[0].volume_ml
        self.start_pump(dispense_rate, unit=unit)
        start_time = time.time()
        self.nozzle.move_by(point=path, safe=False, wait_until_idle=False)
        # wait until motion stops
        self.nozzle.wait_until_idle()
        self.stop_pump()
        pump_time = time.time() - start_time
        dispensed_volume = self.cavro.cavro_list[0].volume_ml - prev_volume

        # Set motor speeds back.
        for ax in axes:
            ax_id = axis_order[ax]
            self.motors.set_speed(id=ax_id, speed=prev_speeds[ax_id], unit=prev_speed_units[ax_id])
        return dispensed_volume, pump_time

    def dispense_on_all(self, path, _time, dispense_rate=None, unit="mL"):
        """
        Will dispense on all slides sequentially.
        Relative move during dispense, given a path, time to complete movement,
        and dispense rate.

        Maybe need to expose offset as an input, for generality.

        Args:
            path : A Point describing the spray path that the nozzle will
                   traverse.
            _time : The time that the traversal will take.
            dispense_rate : The value of the rate to dispense fluid.
            unit : The unit of the rate to dispense fluid.

        Returns:
            [[volume, time], ...] where volume is the dispensed volume in mL, and
            pump_time is an estimate of the dispense duration in seconds.
        """ # TODO: move to nozzle wrapper?
        slide_locs = spraycoater_maps["slide_corners"]
        offset = Point({ # Offset to get to top centre of slide
                "x": 2.54/2,
                "y": -1,
                "z": 0,
                "z1": 0,
                "z2": 0}, units="cm")
        actual_dispense_data = []
        for slide_loc in slide_locs:
            loc = slide_loc + offset
            self.nozzle.move_to(point=loc, safe=True, wait_until_idle=True)
            # now at top centre of slide, begin dispense.
            actual_dispense_data.append(self.dispense_and_move(path, _time, dispense_rate, unit))
        return actual_dispense_data

    def load_new_solvent(self,
                         load_volume=None,
                         _rinse_volume=None,
                         # waste_tray_id=None,
                         num_flushes=1):
        # before running this script, switch tube in back to new solvent vial
        """
        Loads new solvent into the line, purging old fluid into the selected
        waste tray.

        Args:
            load_volume : The volume to load after the rinses.
            _rinse_volume : The amount to use during each rinse.
            waste_tray_id : The waste tray to purge into.
            num_flushes : The number of times to flush.
        """ # TODO: move to nozzle wrapper?

        if load_volume is None:
            load_volume = rinse_load_volume
        if _rinse_volume is None:
            _rinse_volume = rinse_volume
        # if waste_tray_id is None:
        #     waste_tray_id = sample_tray_ids["waste"]
        # rinse_loc = spraycoater_maps["sample_trays"][waste_tray_id]
        rinse_loc = spraycoater_maps["waste_beaker"]
        self.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
        # home pumps
        self.cavro.home(0)
        for i in range(num_flushes):
            # load 1.5mL water from solvent vial
            self.cavro.load_solvent(0, rinse_volume["value"], rinse_volume["unit"], return_after=True)
            # dispense 1.5ml
            self.mist(rinse_volume["value"], rinse_volume["unit"], speed=rinse_volume["unit"])
        self.cavro.load_solvent(0, load_volume["value"], load_volume["unit"], return_after=True)

    def multi_line_dispense(self,
                            spray_path,
                            inc_path,
                            _time=1,
                            num_passes=1,
                            num_lines=1,
                            dispense_rate_ml=0,
                            ultrasonic_power=0,
                            pause_time=0):
        """
        General method for dispensing multiple lines.
        Assumes that the nozzle is at the starting location.

        Args:
            spray_path : A Point describing the line that will be sprayed
                         and repeated.
            inc_path : A Point describing the increment path to traverse between
                       each iteration of spray_path.
            _time : The time that each traversal of spray_path will take (sec).
            num_passes : The number of times to repeat the full pattern.
            num_lines : The number of lines to draw per pass.
            dispense_rate_ml : The value of the rate to dispense fluid (mL).
            ultrasonic_power : The power to set the ultrasonic generator to (%).
            pause_time : The time to wait for combusion between passes.

        Returns:
            [[volumes], [times]] where each volume is the dispensed volume in
            mL, and each time is an estimate of the dispense duration in seconds.
        """ # TODO: move to nozzle wrapper?

        self.nozzle.spray_on(ultrasonic_power)
        actual_dispense_time = []
        actual_dispense_vol = []

        # Save the initial location so we can find offsets.
        init_point = self.nozzle.get_current_point()
        for _pass in range(num_passes):
            for line in range(num_lines):
                _spray_path = spray_path
                if line % 2 == 1:
                    # start at end, and spray towards beginning.
                    _spray_path = -spray_path
                # self.nozzle.move_by(point=_spray_path, safe=False, wait_until_idle=True) # move to start of line
                dispense_vol, dispense_t = self.dispense_and_move(_spray_path, _time, dispense_rate_ml, "mL")
                actual_dispense_vol.append(dispense_vol)
                actual_dispense_time.append(dispense_t)
                if line < num_lines - 1: # After every line except the last one:
                    self.nozzle.move_by(point=inc_path, safe=False, wait_until_idle=True)
            # return to initial position and wait for anneal.
            if _pass < num_passes - 1:  # After every pass except the last one:
                self.nozzle.move_to(point=init_point, safe=False, wait_until_idle=True)
                time.sleep(pause_time)

        self.nozzle.spray_off()

        return actual_dispense_vol, actual_dispense_time

    def linear_pattern_spray(self, len, dx, n_lines, n_passes, _time, flowrate, power, pause):
        """
        Non-general method for dispensing multiple lines, only vertical lines.
        Assumes that the nozzle is at the starting location.
        Consider using multi_line_dispense for generality.
        Will eventually be phased out.

        Args:
            len : The length of the vertical line in mm.
            dx : The increment distance in mm.
            n_lines : The number of lines to draw per pass.
            n_passes : The number of times to repeat the full pattern.
            _time : The time that each traversal of spray_path will take (sec).
            flowrate : The value of the rate to dispense fluid (mL).
            power : The power to set the ultrasonic generator to (%).
            pause : The time to wait for combusion between passes.

        Returns:
            [volume, time] where volume is the dispensed volume in
            mL, and time is an estimate of the dispense duration in seconds.
        """ # TODO: move to nozzle wrapper?

        # this function is a simplified version of multi_line_dispense. This one can only do a vertical spray pattern.
        # To calculate the amount of fluid sprayed, multiply flowrate*_time*num_passes
        #   len = the length of the pattern in mm
        #   dx = the incremental distance between each spray pass in mm
        #   n_lines = the number of vertical lines in the pattern
        #   n_passes = the number of times the pattern repeats and passes over itself
        #   _time = the amount of time sprayed per pass in seconds
        #   flowrate = the flow rate of spray in mL/s
        #   power = the power of the ultrasonicator in % from max (50% = 3 watts)
        #   pause = time paused between passes. To allow for combustion to happen.

        warnings.warn(DeprecationWarning("linear_pattern_spray() will be \
                                          phased out in the future. Consider \
                                          using multi_line_dispense()"))

        increment = Point({  # incremental distance between each spray pass
            "x": dx}, units="mm")

        # Activate ultrasonic generator
        self.nozzle.trigger_on()
        self.nozzle.set_generator_power(power,type="%")
        # activate air solenoid
        self.nozzle.air_on()

        if n_lines % 2 == 0: #is even
            return_path = Point({  # path of spray movement
                "x": -1*dx*(n_lines-1)}, units="mm")
        else: #is odd
            return_path = Point({  # path of spray movement
                "x": -1*dx*(n_lines-1),
                "y": len}, units="mm")

        sprayed_vol = 0
        spray_t = 0
        for k in range(n_passes):
            j = -1
            for i in range(n_lines):
                spray_path = Point({  # path of spray movement
                    "y": j*len}, units="mm")

                dispense_vol, dispense_t = self.dispense_and_move(spray_path, _time, flowrate, "mL")
                spray_t = spray_t + dispense_t
                sprayed_vol = sprayed_vol + dispense_vol
                if i < n_lines-1:
                    self.nozzle.move_by(increment, safe=False)
                j = j*-1
            self.nozzle.move_by(return_path, safe=False, wait_until_idle=True)
            if k < n_passes-1:
                time.sleep(pause)



        self.nozzle.air_off()
        self.nozzle.set_generator_power(0, type="%")
        self.nozzle.trigger_off()

        return sprayed_vol, spray_t

    def refresh_solvent(self,
                        rinse_volume=1,
                        num_rinses=2,
                        load_volume=1,
                        flow_rate=0.3,
                        generator_power=50,
                        home_motors=False):
        """
        Refreshes the solvent in the line with new solvent.
        Purges the old solvent to the waste sample tray, and performs
        a number of rinses with new solvent.
        Finally, loads new solvent into the syringe.
        Can also serve to home the motors and the syringe pumps!

        Args:
            rinse_volume : The volume of solvent to rinse with each time.
            num_rinses : The number of times to rinse.
            load_volume : The final volume to load.
            flow_rate : The flow rate to rinse and load at, in mL/s
            generator_power : The power to apply to the ultrasonic generator in %.

        Returns:
            The volume drawn into the syringe on the final load step.
        """
        # waste_tray_id = sample_tray_ids["waste"]
        # waste_point = spraycoater_maps["sample_trays"][waste_tray_id]
        waste_point = spraycoater_maps["waste_beaker"]
        if home_motors:
            self.motors.home_all_axes()
        self.nozzle.move_to(point=waste_point, safe=True, wait_until_idle=True)
        self.cavro.home(0)

        for _ in range(num_rinses):
            self.cavro.smart_load_solvent(0, requested_volume=rinse_volume,
                                          unit="mL", speed=flow_rate,
                                          return_after=True)
            self.mist(rinse_volume, "mL", speed=flow_rate, generator_power=generator_power)

        self.cavro.smart_load_solvent(0, requested_volume=load_volume,
                                      unit="mL", speed=flow_rate,
                                      return_after=True)
        # if home_motors:
        # self.motors.home_all_axes()

    def spray_script(self):
        """
        Executes a spray_script, connected to the spray_script GUI element.
        As of now, no longer implemented.
        """
        raise NotImplementedError("Go to spraycoater_controller.py and implement your own spray script!")

    def perform_spraycoat(self, parameters=None):
        """
        Performs the spraycoat task.

        Args:
            parameters : The sample that requested the spraycoat task.
                     Is probably some kind of nested dictionary with many
                     parameters.
        Returns:
            Something about the realised parameters, including the realised
            volumes, flowrates, spraytimes, etc. Alternatively, nothing if
            realised parameters are simply appended to the sample dictionary.
        """
        if parameters is None:
            # parameters = get_generic_sample()
            parameters = get_experimental_params()
            self.initialize_parameters(**get_non_experimental_params())
            print("No sample supplied, using generic sample.")

        # print(parameters)  # todo replace all print statements with logging

        """ Parameter setup """
        # Something that traverses sample, and grabs relevant parameters
        # Need to prepare:
        # - Rinse volume
        # - Number of rinses
        # - Solvent load volume
        # - Rinse flow rate
        # - Rinse generator power
        # - Air gap volume
        # - Container Point
        # - Sample draw volume
        # - Slide Point
        # - Spray path
        # - Increment path
        # - Spray time
        # - Number of passes
        # - Number of lines
        # - Dispense flow rate
        # - Dispense generator power
        # - Dispense burn (anneal) time
        # - Rinse volume
        # - Number of rinses
        # - Solvent load volume
        # - Rinse flow rate
        # - Rinse generator power
        spray_width = Point(parameters["spray_width"])
        spray_length = Point(parameters["spray_length"])
        starting_point_offset = Point(self.starting_point_offset)
        spray_height = Point(parameters["spray_height"])
        sample_draw_location = Point(self.sample_draw_location)
        self.hot_plate.set_temp(parameters["combustion_temp"])

        for k, v in parameters.items():
            print(k, v)
        air_buffer = 0.00  # mL

        """ Rinse """
        print(f"Pre-cycle rinse, will rinse {self.num_rinses} time(s), and fill syringe with {self.solvent_load_volume:.3f}.")
        self.refresh_solvent(rinse_volume=self.rinse_volume,
                             num_rinses=self.num_rinses,
                             load_volume=self.solvent_load_volume,
                             flow_rate=self.rinse_flow_rate,
                             generator_power=self.rinse_generator_power,
                             home_motors=True)
        """ Fill air gap """

        print(f"Introducing air gap of {self.air_gap:.3f} mL.")
        self.draw_nozzle(self.air_gap + air_buffer, "mL", engage_needle=False)
        # self.mist(air_buffer, "mL", speed=0.01, wait=True)

        """ Wait for temperature to hit at least requested temperature """
        # Should turn this into a function for prettiness
        print(f"Heating hot plate from {self.hot_plate.surface_mapped:.2f} to {parameters['combustion_temp']:.2f}.")
        while True:
            # Use this when air blade is in so we're not waiting forever for temp drops:
            # if abs(self.hot_plate.surface_mapped - parameters["combustion_temp"]) < 5:
            if self.hot_plate.surface_mapped >= parameters["combustion_temp"]:
                print(f"Temperature reached. Requested:{parameters['combustion_temp']:.2f}, Measured:{self.hot_plate.surface_mapped:.2f}')")
                break
            time.sleep(0.25)

        """ Draw from container """
        print(f"Drawing {parameters['sample_draw_volume']:.3f} mL from {sample_draw_location}.")
        self.draw_from_container(container_point=sample_draw_location,
                                 draw_volume={"value": parameters["sample_draw_volume"],
                                              "unit": "mL"},
                                 wait_time=self.sample_draw_wait,
                                 method=self.pierce_method)

        """ Move to slide location """
        # Optionally offset the initial spray location, and adjust the spray height so that it is above the substrate.
        slide_loc = spraycoater_maps["slide_corners"][self.slide_location_index]
        spray_loc = slide_loc + starting_point_offset + spray_height

        print(f"Moving to {slide_loc}, spraying from {spray_height} above slide.")
        self.nozzle.move_to(point=spray_loc, safe=True, wait_until_idle=True)

        """ Multiline dispense """
        increment = spray_width/parameters["num_lines"]
        _time = parameters["spray_volume"]/parameters["spray_flow_rate"]/parameters["num_lines"]/parameters["num_passes"]
        vols, ts = self.multi_line_dispense(spray_path=spray_length,
                                            inc_path=increment,
                                            _time=_time,
                                            num_passes=parameters["num_passes"],
                                            num_lines=parameters["num_lines"],
                                            dispense_rate_ml=parameters["spray_flow_rate"],
                                            ultrasonic_power=self.spray_generator_power,
                                            pause_time=parameters["combustion_time"])
        sprayed_vol = sum(vols)
        spray_t = sum(ts)
        print(sprayed_vol)
        print(spray_t)

        self.hot_plate.set_temp(self.min_temperature)

        """ Rinse """
        print(f"Post-cycle rinse, will rinse {self.num_rinses} time(s), and fill syringe with {self.solvent_load_volume:.3f}.")
        self.refresh_solvent(rinse_volume=self.rinse_volume,
                             num_rinses=self.num_rinses,
                             load_volume=self.solvent_load_volume,
                             flow_rate=self.rinse_flow_rate,
                             generator_power=self.rinse_generator_power,
                             home_motors=False)

        print(f"Returning to home position.")
        self.nozzle.move_to(point=Point({"x": 0,
                                         "y": 0,
                                         "z": 0,
                                         "z1": 0,
                                         "z2": 0}, units="mm"),
                                         safe=True, wait_until_idle=True)

        """ Data organisation """

        return "Spraycoated."
        # do some file saves here or something.
