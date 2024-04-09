import time
# from src.spraycoater.tools.dicts_lists import cavro_ports, \
#                               arduino_digital_device_to_id
try:
    from src.spraycoater.arduino_controller import DumbHotPlate, MeanCalculator
    from src.spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params
except ModuleNotFoundError as e:
    from spraycoater.arduino_controller import DumbHotPlate, MeanCalculator
    from spraycoater.tools.create_generic_sample import get_non_experimental_params, get_experimental_params
from .spraycoater_nozzle_wrapper import SpraycoaterNozzleWrapper
from .point import Point, NozzlePoint
from .create_geometry import circle
from .spraycoater_points import spraycoater_points
from .dicts_lists import spraycoater_maps, \
                         mist_speed, \
                         draw_speed, \
                         rinse_load_volume, \
                         rinse_speed, \
                         rinse_volume
from .preheat_manager import PreheatManager
from .status_watchdog import StatusWatchdog
import os
import random
import numpy as np
import warnings
import copy

import keyboard

try:
    from src.spraycoater.tools.dicts_lists import cavro_ports, \
                              arduino_digital_device_to_id, \
                              arduino_digital_device_to_pin
except ModuleNotFoundError as e:
    from spraycoater.tools.dicts_lists import cavro_ports, \
                              arduino_digital_device_to_id, \
                              arduino_digital_device_to_pin
from unittest.mock import MagicMock
import logging
logger = logging.getLogger(__name__)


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
        nozzle : SpraycoaterNozzleWrapper object, requires access to arduino and
                 motor controllers. Abstracts away the motors and the arduino,
                 in favour of usage like nozzle.move_to(), nozzle.extend().
    """

    def __init__(self, parent=None, controllers=None, save_file_path=None):
        self._controllers = controllers
        self._parent = parent
        try:
            self.ard = self._controllers["arduino"]
            self.cavro = self._controllers["cavro"]
            self.motors = self._controllers["motors"]
            # self.obs = MagicMock()
        except Exception as e:
            raise ValueError(f"Error when trying to access \
                             arduino, cavro, and motor controllers.\n \
                             Controllers dict: {self._controllers}")
        # self._update_msg = "Spraycoater object initializing."
        self.preheat_manager = PreheatManager(spraycoater=self, polling_period=3)
        self.status_watchdog = StatusWatchdog(spraycoater=self)
        self._update_msg = ""
        self.set_status_update("Sprayoater object initializing")
        self.init_nozzle()
        self.init_hot_plate(save_file_path)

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
        self.set_status_update("Idle")
        self.sonic_bath_time = None
        self.wait_after_spraycoat = 0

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
            logger.info(e)

    def init_hot_plate(self, save_file_path=None):
        """
        The hot plate requires that the Arduino and NIDAQ controllers be present.
        """
        try:
            if "arduino" not in self._controllers:
                raise ValueError("No arduino controller provided to spraycoater_controller")
            if "nidaq" not in self._controllers:
                raise ValueError("No motor controller provided to spraycoater_controller")
            self.hot_plate = DumbHotPlate(self._controllers["arduino"], self._controllers["nidaq"], save_file_path)
            self.hot_plate.set_temp(0)
            self.mean_calculator = MeanCalculator(dhp=self.hot_plate, polling_period=1)
        except Exception as e:
            logger.info(e)

    def initialize_parameters(self, **kwargs):
        for key, val in kwargs.items():
            setattr(self, key, val)

    def is_light_curtain_blocked(self):
        return not self.ard.read_light_curtain()

    def draw_from_container(self,
                            container_point=None,
                            draw_volume=None,
                            wait_time=0,
                            method="motor",
                            num_pipette_mixes = 0,
                            pipette_mix_amount=3,
                            press_enter_to_draw=False):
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

        # wait for user to put vial in place
        if press_enter_to_draw:
            input("Press Enter to draw from vial")

        # Move to location above container, extend, and drop down.
        self.nozzle.move_to(point=container_point, safe=True, wait_until_idle=True)
        self.nozzle_pierce(method=method, wait_time=wait_time)
        # begin mixing of solution by repeated aspiration (like pipette mixing)
        self.pipette_mix(num_pipette_mixes, pipette_mix_amount, 0.2, 0.5)

        #Draw the requested amount of fluid.
        self.draw_nozzle(draw_volume["value"], draw_volume["unit"], engage_needle=False)
        # self.nozzle.retract()
        self.nozzle_unpierce(method=method, wait_time=wait_time)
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
            plus_z_buffer = spraycoater_points["plus_z_buffer"]
            self.nozzle.move_by(point=plus_z_buffer, safe=False, wait_until_idle=True)
            self.nozzle.extend()
            time.sleep(wait_time)
            self.nozzle.move_by(point=-plus_z_buffer, safe=False, wait_until_idle=True)
        elif method == "air":
            self.nozzle.extend()
            time.sleep(wait_time)

    def nozzle_unpierce(self, method="motor", wait_time=0):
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
            plus_z_buffer = spraycoater_points["plus_z_buffer"]
            self.nozzle.move_by(point=plus_z_buffer, safe=False, wait_until_idle=True)
            self.nozzle.wait_until_idle()
            time.sleep(wait_time)
            self.nozzle.retract()
        elif method == "air":
            time.sleep(wait_time)
            self.nozzle.retract()

    def sonicate_bath(self, state=True):
        if state:
            self.ard.set_pin_high(arduino_digital_device_to_pin["ultrasonic_bath"])
        else:
            self.ard.set_pin_low(arduino_digital_device_to_pin["ultrasonic_bath"])

    def draw_nozzle(self, volume, volume_unit, engage_needle=True, draw_speed_mL_s=0.05):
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
        self.cavro.move_valve(i=0,
                        valve_pos=cavro_ports["nozzle"])

        if engage_needle:
            self.nozzle.extend()
            # time.sleep(0.1)
            time.sleep(1)

        # fill syringe with requested volume
        prev_volume = self.cavro.cavro_list[0].volume_ml
        try:
            speed_in_counts = self.cavro.get_in_counts(i=0, value=draw_speed_mL_s, prev_type="mL")
            self.cavro.move_rel(i=0, val=volume, unit=volume_unit, speed_in_counts=speed_in_counts)
        except Exception as e:
            logger.info(e)

        time.sleep(5)

        if engage_needle:
            self.nozzle.retract()

        return self.cavro.cavro_list[0].volume_ml - prev_volume

    def pipette_mix(self, num_pipette_mixes, pipette_mix_amount, pipette_mix_flowrate_in, pipette_mix_flowrate_out,  engage_needle=True):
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
        logger.info('will pipette mix {} mL {} times at {} mL/s in and {} mL/s out'.format(num_pipette_mixes,pipette_mix_amount, pipette_mix_flowrate_in, pipette_mix_flowrate_out))
        self.cavro.move_valve(i=0,
                              valve_pos=cavro_ports["nozzle"])

        if engage_needle:
            self.nozzle.extend()
            # time.sleep(0.1)
            time.sleep(1)

        for i in range(num_pipette_mixes):
            # fill syringe with pipette_mix_amount
            logger.info('drawing {} of {} mixes'.format(i+1,num_pipette_mixes))
            try:
                speed_in_counts = self.cavro.get_in_counts(i=0, value=pipette_mix_flowrate_in, prev_type="mL")
                self.cavro.move_rel(i=0, val=pipette_mix_amount, unit="mL", speed_in_counts=speed_in_counts) # positive volume
            except Exception as e:
                logger.info(e)
            time.sleep(pipette_mix_amount/pipette_mix_flowrate_in)
            # expel syringe pipette_mix_amount
            logger.info('ejecting {} of {} mixes'.format(i+1,num_pipette_mixes))
            try:
                speed_in_counts = self.cavro.get_in_counts(i=0, value=pipette_mix_flowrate_out, prev_type="mL")
                self.cavro.move_rel(i=0, val=-pipette_mix_amount, unit="mL", speed_in_counts=speed_in_counts) # negative volume
            except Exception as e:
                logger.info(e)
            time.sleep(pipette_mix_amount/pipette_mix_flowrate_out)

        logger.info('done mixing')
        return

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
            logger.info(e)
        #Deactivate trigger
        self.nozzle.trigger_off()

    def start_pump(self, speed=None, unit="mL"):
        """
        Start pumping syringe pump out at specifed speed.

        Args:
            speed : The value of the speed to dispense at.
            unit : The unit of the speed to dispense at.
        """        # TODO: move into pump wrapper
        if speed is None:
            mist_speed_counts = self.cavro.get_in_counts(i=0, value=mist_speed["value"], prev_type=mist_speed["unit"])
        else:
            mist_speed_counts = self.cavro.get_in_counts(i=0, value=speed, prev_type=unit)

        self.cavro.move_valve(i=0,
                        valve_pos=cavro_ports["nozzle"])
        time.sleep(0.05)
        try:
            self.cavro.move_abs(i=0, val=0, unit="mL", speed_in_counts=mist_speed_counts, wait=False)
        except Exception as e:
            logger.info(e)

    def stop_pump(self):
        """
        Stops the pump.
        """ # Move into pump wrapper
        self.cavro.stop(0)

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
        rinse_loc = spraycoater_points["waste_beaker"]
        self.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
        # home pumps
        self.cavro.home(0)
        for i in range(num_flushes):
            # load 1.5mL water from solvent vial
            self.cavro.load_solvent(0, rinse_volume["value"], rinse_volume["unit"], return_after=True)
            # dispense 1.5ml
            self.mist(rinse_volume["value"], rinse_volume["unit"], speed=rinse_volume["unit"])
        self.cavro.load_solvent(0, load_volume["value"], load_volume["unit"], return_after=True)

    def spot_dispense(self,
                      spray_volume=0,
                      spray_flow_rate=0,
                      num_passes=1,
                      pause_time=0,
                      ultrasonic_power=50):
        """
        General method for dispensing multiple lines.
        Assumes that the nozzle is at the starting location.

        Args:
            spray_volume : The total volume to spray (mL).
            spray_flow_rate: The rate at which fluid is sprayed (mL/s).
            num_passes : The number of times to repeat the spot deposition.
            pause_time : The time to wait for combusion between passes.
            ultrasonic_power : The power to set the ultrasonic generator to (%).

        Returns:
            [[volumes], [times]] where each volume is the dispensed volume in
            mL, and each time is an estimate of the dispense duration in seconds.
        """
        _time = spray_volume / spray_flow_rate / num_passes
        vols = []
        times = []
        self.nozzle.spray_on(ultrasonic_power)
        for i in range(num_passes):
            prev_volume = self.cavro.cavro_list[0].volume_ml
            self.start_pump(spray_flow_rate, unit="mL")
            start_time = time.time()
            time.sleep(_time)
            self.stop_pump()
            times.append(time.time() - start_time)
            vols.append(self.cavro.cavro_list[0].volume_ml - prev_volume)
            time.sleep(pause_time)
        self.nozzle.spray_off()
        return vols, times

    def circle_dispense(self,
                        center=100,
                        radius=20,
                        num_vertices=100,
                        num_passes=1,
                        spray_flow_rate=0,
                        spray_volume=0,
                        ultrasonic_power=50,
                        pause_time=0,
                        height=0):
        motor = self.motors
        motor.create_streams_and_buffers()
        circle_trajectory = circle(center=center,radius=radius,num_vertices=num_vertices)
        spray_time = spray_volume/spray_flow_rate/num_passes # in seconds
        nozzle_speed = 2*np.pi*radius/spray_time
        self.nozzle.prepare_trajectory(circle_trajectory, nozzle_speed, height)
        vols = []
        times = []
        self.nozzle.spray_on(ultrasonic_power)
        for _ in range(num_passes):
            prev_volume = self.cavro.cavro_list[0].volume_ml
            self.start_pump(spray_flow_rate, unit="mL")
            start_time = time.time()
            self.nozzle.start_trajectory()
            while self.nozzle.motors.is_busy_any():
                pass
            self.stop_pump()
            times.append(time.time() - start_time)
            vols.append(self.cavro.cavro_list[0].volume_ml - prev_volume)
            time.sleep(pause_time)
        self.nozzle.spray_off()
        return vols, times


    def multi_line_dispense(self,
                            spray_path,
                            inc_path,
                            _time=1,
                            num_passes=1,
                            num_lines=1,
                            dispense_rate_ml=0,
                            ultrasonic_power=0,
                            pause_time=0,
                            move_up_during_pause=False,
                            air_flow_rate = 73):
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
            move_up_during_pause : If true, moves the nozzle out of the way during pause time
            air_flow_rate: if >= 0, sets the value of the pwm as %. If < 0, turns the solenoid on/off

        Returns:
            [[volumes], [times]] where each volume is the dispensed volume in
            mL, and each time is an estimate of the dispense duration in seconds.
        """ # TODO: move to nozzle wrapper?

        self.nozzle.spray_on(ultrasonic_power,air_flow_rate=air_flow_rate)
        actual_dispense_time = []
        actual_dispense_vol = []

        # Save the initial location so we can find offsets.
        init_point = self.nozzle.get_current_point()
        for _pass in range(num_passes):
            for line in range(num_lines):
                logger.info(f"line {_pass*num_lines + line+1} out of {num_passes*num_lines} total lines")
                _spray_path = spray_path
                if line % 2 == 1:
                    # start at end, and spray towards beginning.
                    _spray_path = -spray_path
                dispense_vol, dispense_t = self.dispense_and_move(_spray_path, _time, dispense_rate_ml, "mL")
                actual_dispense_vol.append(dispense_vol)
                actual_dispense_time.append(dispense_t)
                if line < num_lines - 1: # After every line except the last one:
                    self.nozzle.move_by(point=inc_path, safe=False, wait_until_idle=True)
            # return to initial position and wait for anneal.
            if _pass < num_passes - 1:  # After every pass except the last one:
                self.nozzle.move_to(point=init_point, safe=False, wait_until_idle=True)
                if move_up_during_pause:
                    self.nozzle.spray_off()
                    self.nozzle.move_to(point=init_point, safe=False, wait_until_idle=True)
                    safe_point = NozzlePoint(init_point)
                    safe_point.p["z"] = 0
                    safe_point.p["z2"] = 0
                    self.nozzle.move_to(point=safe_point, safe=False, wait_until_idle=True)
                    time.sleep(pause_time)
                    self.nozzle.spray_on(ultrasonic_power,air_flow_rate=air_flow_rate)
                    self.nozzle.move_to(point=init_point, safe=False, wait_until_idle=True)
                    # self.nozzle.move_by(point=NozzlePoint({"z": -50}, units="mm"), safe=False, wait_until_idle=True)
                else:
                    self.nozzle.move_to(point=init_point, safe=False, wait_until_idle=True)
                    time.sleep(pause_time)

        self.nozzle.spray_off()

        return actual_dispense_vol, actual_dispense_time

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
        waste_point = spraycoater_points["waste_beaker"]
        if home_motors:
            self.motors.home_all_axes()
        self.nozzle.move_to(point=waste_point, safe=True, wait_until_idle=True)
        self.cavro.home(0)

        for _ in range(num_rinses):
            self.cavro.smart_load_solvent(0, requested_volume=rinse_volume,
                                          unit="mL", speed=flow_rate,
                                          return_after=True)
            self.nozzle.spray_on(power=generator_power)
            self.mist(rinse_volume, "mL", speed=flow_rate, generator_power=generator_power)
            self.nozzle.spray_off()

        self.cavro.smart_load_solvent(0, requested_volume=load_volume,
                                      unit="mL", speed=flow_rate,
                                      return_after=True)

    def wait_for_temp(self, desired_temp=50, temp_eps=5, timeout=7200, polling_period=4):
        """
        Blocks until the desired temperature, or a given timeout is reached.

        Args:
            desired_temp : The temperature to wait for before continuing.
            temp_eps : The temperature range to detect within.
                       Blocking will end when the measured temperature is
                       within temp_eps degrees of desired_temp.
            timeout : The time in seconds to wait for before continuing.
                      Defaults to 2 hours.
            polling_period : Time in seconds between checking break conditions.
        """
        wait_time_start = time.time()
        self.hot_plate.go_to_temp(target_temp=desired_temp, temp_eps=temp_eps, ramp=10, enable_air_cooling=self.use_air_blade)
        while not self.hot_plate.ramp_temp_reached:
            # Use this when air blade is in so we're not waiting forever for temp drops:
            logger.info(f"Current temperature: {self.hot_plate.surface_temperature:.2f}, Target temperature: {desired_temp:.2f}, \
                          Setpoint: {self.hot_plate.temp_pid.setpoint:.2f}, \
                          Duty cycle: {self.hot_plate.duty_cycle:.2f}.")
            # if keyboard.is_pressed("ctrl+alt+y"):
            #     logger.info("Skip triggered")
            #     logger.info(f"wait_for_temp() overriden. Starting spray at {self.hot_plate.surface_temperature:.2f} degrees.")
            #     break
            if time.time() - wait_time_start > timeout:
                logger.info(f"Timeout of {timeout} seconds exceeded. Starting spray at {self.hot_plate.surface_temperature:.2f} degrees.")
                break
            time.sleep(polling_period)
        logger.info(f"Temperature reached. Requested:{desired_temp:.2f}, Measured:{self.hot_plate.surface_temperature:.2f}, Setpoint: {self.hot_plate.temp_pid.setpoint:.2f})")

    def wash_nozzle(self, cycles=5, period=1, purge_time=5):
        """
        Repeatedly performs a needle cleaning step:
            1. Dips the nozzle into the solvent bath and extends/retracts.
            2. removes the nozzle from the bath and extends/retracts.

            cycles: one cycle includes dip nozzle -> extend -> retract -> remove from bath -> extend -> retract
            period: time it takes for the needle to extend/retract in seconds
            purge_time: amount of time the nozzle air stays on in seconds
        """
        def extend_retract(period):
            """Repeatedly extends/retracts the needle."""
            self.nozzle.extend()
            time.sleep(period/2)
            self.nozzle.retract()
            time.sleep(period/2)

        self.nozzle.move_to(point=spraycoater_points["bath_needle_dip"], safe=True, wait_until_idle=True)

        for i in range(cycles):
            # extend/retract from high position
            extend_retract(period)
            # move to low position
            self.nozzle.move_to(point=spraycoater_points["bath_nozzle_dip"], safe=False, wait_until_idle=True)
            # extend/retract from low position
            extend_retract(period)
            # move back to high position
            self.nozzle.move_to(point=spraycoater_points["bath_needle_dip"], safe=False, wait_until_idle=True)

        # Run the nozzle for some seconds, to get it as clean as we can.
        self.nozzle.spray_on(power=50)
        time.sleep(purge_time)
        self.nozzle.spray_off()

    def ultrasonic_dip(self, repeats=5, period=1, purge_time=5):
        """
        Repeatedly performs a needle cleaning step:
            1. Dips the nozzle into the solvent bath, turns on the bath, and repeatedly extends/retracts.
            2. Repeatedly extends the needle into the solvent bath, retracts the needle, and turns on the nozzle generator.
        """
        def extend_retract(repeats, period, spray=False):
            """Repeatedly extends/retracts the needle."""
            for i in range(repeats):
                self.nozzle.extend()
                time.sleep(period/2)
                self.nozzle.retract()
                if spray:
                    self.nozzle.spray_on(power=50)
                time.sleep(period/2)
                if spray:
                    self.nozzle.spray_off()

        # First do nozzle dip without nozzle generator.
        self.nozzle.move_to(point=spraycoater_points["ultrasonic_bath_nozzle_dip"], safe=True, wait_until_idle=True)
        self.sonicate_bath(state=True)
        extend_retract(repeats, period, spray=False)
        # Second do needle dip with nozzle generator.
        self.nozzle.move_to(point=spraycoater_points["ultrasonic_bath_needle_dip"], safe=False, wait_until_idle=True)
        extend_retract(repeats, period, spray=True)
        self.sonicate_bath(state=False)
        # Run the nozzle for some seconds, to get it as clean as we can.
        self.nozzle.spray_on(power=50)
        time.sleep(purge_time)
        self.nozzle.spray_off()

    def transfer_vial(self, to_external_station=False, delay=5, press_enter_to_transfer=False):

        """
        Actuates pneumatic rail and reads the sensor values accordingly

        :param delay: delay for waiting to read cylinder switch on the spraycoater side of the transfer rail
        :param to_external_station :TRUE if desired vial position is inside the dosing station
                                    FALSE if desired vial position is outside the spraycoater
        :param press_enter_to_transfer:
        :returns: FALSE if sensor is no longer present in the spraycoater
                  TRUE if sensor detects vial in spraycoater

        """

        if to_external_station:
            if press_enter_to_transfer:
                input("Press Enter to draw from vial")
            self.ard.set_pin_high(arduino_digital_device_to_pin["vial_transfer_rail"])
            time.sleep(delay)
            transfer_success = self.ard.read_digital(arduino_digital_device_to_pin["vial_transfer_sensor_inside"])
        else:
            if press_enter_to_transfer:
                input("Press Enter to draw from vial")
            self.ard.set_pin_low(arduino_digital_device_to_pin["vial_transfer_rail"])
            time.sleep(delay)
            print(arduino_digital_device_to_pin["vial_transfer_sensor_inside"])
            print("Read: " + str(self.ard.read_digital(arduino_digital_device_to_pin["vial_transfer_sensor_inside"])))

            response = self.ard.read_digital(arduino_digital_device_to_pin["vial_transfer_sensor_inside"])

            if int(response) == 0:
                transfer_success = True
            else:
                transfer_success = False
            print(transfer_success)
        return transfer_success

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
            logger.info("No sample supplied, using generic sample.")
            parameters = get_experimental_params()
            self.initialize_parameters(**get_non_experimental_params())

        """ Parameter setup """
        self.hot_plate.set_temp(parameters["combustion_temp"])

        for k, v in parameters.items():
            logger.info(f"{k}: {v}")

        sonic_start = time.time()
        if self.sonic_bath_time is not None:
            self.sonicate_bath(state=True)

        self.motors.home_all_axes()
        # self.ultrasonic_dip(repeats=5, period=1, purge_time=5)
        """ Rinse """
        self.set_status_update("Pre-spray rinse")
        logger.info(f"Pre-cycle rinse, will rinse {self.num_rinses} time(s), and fill syringe with {self.solvent_load_volume:.3f}.")
        self.refresh_solvent(rinse_volume=self.rinse_volume,
                             num_rinses=self.num_rinses,
                             load_volume=self.solvent_load_volume,
                             flow_rate=self.rinse_flow_rate,
                             generator_power=self.rinse_generator_power,
                             home_motors=False)
        """ Fill air gap """
        self.set_status_update("Fill air gap")
        logger.info(f"Introducing air gap of {self.air_gap:.3f} mL.")
        self.draw_nozzle(self.air_gap, "mL", engage_needle=False)

        """ Wait for temperature to hit at least requested temperature """
        self.set_status_update("Changing temperature to setpoint")
        logger.info(f"Heating hot plate from {self.hot_plate.surface_temperature:.2f} to {parameters['combustion_temp']:.2f}.")
        self.wait_for_temp(desired_temp=parameters['combustion_temp'])

        """ If we aren't drawing from the vial tray, move to intermediate location to prevent collision with stuff. """
        if self.sample_draw_location in spraycoater_points["manual_vials"]:
            logger.info("Drawing from manual vial")
            self.set_status_update("Move to sample location")
            sample_draw_intermediate = spraycoater_points["sample_draw_intermediate"]
            self.nozzle.move_to(point=sample_draw_intermediate, safe=True, wait_until_idle=True)

        """ wait for sonic bath to reach requested sonication time"""
        while time.time() - sonic_start < self.sonic_bath_time:
            pass

        vial_in_place = self.transfer_vial(to_external_station=False)

        if vial_in_place:

            """ Draw from container """

            self.set_status_update("Draw from container")
            # sample_draw_location = Point(self.sample_draw_location)
            sample_draw_location = NozzlePoint(self.sample_draw_location)
            logger.info(f"Drawing {parameters['sample_draw_volume']:.3f} mL from {sample_draw_location}.")

            self.draw_from_container(container_point=sample_draw_location,
                                     draw_volume={"value": parameters["sample_draw_volume"],
                                                  "unit": "mL"},
                                     wait_time=self.sample_draw_wait,
                                     method=self.pierce_method,
                                     num_pipette_mixes=self.num_pipette_mixes,
                                     pipette_mix_amount=self.pipette_mix_amount,
                                     press_enter_to_draw=self.press_enter_to_draw)

            self.sonicate_bath(state=False)

            """ Move to intermediate location, prevent collision with stuff. """
            if self.sample_draw_location in spraycoater_points["manual_vials"]:
                logger.info("Moving to intermediate location")
                self.set_status_update("Move to waste")
                sample_draw_intermediate = spraycoater_points["sample_draw_intermediate"]
                self.nozzle.move_to(point=sample_draw_intermediate, safe=True, wait_until_idle=True)
            # self.set_status_update("Move to waste")
            # sample_draw_intermediate = spraycoater_points["sample_draw_intermediate"]
            # self.nozzle.move_to(point=sample_draw_intermediate, safe=True, wait_until_idle=True)

            """ Get rid of droplet over waste beaker """
            waste_point = spraycoater_points["waste_beaker"]
            self.nozzle.move_to(point=waste_point, safe=True, wait_until_idle=True)
            self.nozzle.spray_on(self.rinse_generator_power)
            time.sleep(3)
            self.nozzle.spray_off()

            """ Try to spray, check for errors."""
            # extra_volume = parameters["sample_draw_volume"]*0.025
            # self.nozzle.spray_on(self.rinse_generator_power)
            # self.cavro.set_speed(0, speed_in_ml=parameters["spray_flow_rate"])
            # self.cavro.move_rel(i=0, val=-extra_volume, unit="mL")
            # for i in range(10):
            #     errored_out = self.ard.read_generator_error()
            # self.cavro.cavro_list[0].wait_for_ready()
            # self.nozzle.spray_off()
            # if errored_out:
            #     for i in range(5):
            #         self.nozzle.spray_on(self.rinse_generator_power)
            #         time.sleep(1)
            #         self.nozzle.spray_off()

            """ Move to slide location """
            self.set_status_update("Move to slide location")
            # Optionally offset the initial spray location, and adjust the spray height so that it is above the substrate.
            # pattern_start_point = spraycoater_points["slide_corners"][self.slide_location_index]
            pattern_start_point = NozzlePoint(self.pattern_start_point)
            starting_point_offset = NozzlePoint(self.starting_point_offset)
            spray_height = NozzlePoint({"z": float(parameters["spray_height"])}, units="mm")
            # spray_height = NozzlePoint(parameters["spray_height"])
            if spray_height.in_meters().z < 0.005:
                spray_height = NozzlePoint({"z": 5, "units": "mm"})
                logger.info(f"spray_height is less than 5mm. Setting height to 5mm for safety")
            logger.info(f"pattern_start_point: {pattern_start_point}")
            logger.info(f"spray_height: {spray_height}")
            logger.info(f"starting_point_offset: {starting_point_offset}")
            spray_loc = pattern_start_point + starting_point_offset + spray_height
            logger.info(f"spray_loc: {spray_loc}")

            logger.info(f"Moving to {pattern_start_point}, spraying from {spray_height} above slide.")
            self.nozzle.move_to(point=spray_loc, safe=True, wait_until_idle=True)

            """ Dispense fluid """
            self.mean_calculator.start()
            self.set_status_update("Spraying")
            # if parameters["num_lines"] == 0:
            if self.path_type == 'spot':
                # Do a spot dispense
                _time = parameters["spray_volume"]/parameters["spray_flow_rate"]/parameters["num_passes"]
                vols, ts = self.spot_dispense(spray_volume=parameters["spray_volume"],
                                   spray_flow_rate=parameters["spray_flow_rate"],
                                   num_passes=parameters["num_passes"],
                                   pause_time=parameters["combustion_time"],
                                   ultrasonic_power=self.spray_generator_power
                                   )
            elif self.path_type == 'raster':
                spray_width = NozzlePoint(parameters["spray_width"])
                spray_length = NozzlePoint(parameters["spray_length"])
                if parameters["num_lines"] > 1:
                    increment = spray_width/(parameters["num_lines"]-1)
                else:
                    increment = 0
                _time = parameters["spray_volume"]/parameters["spray_flow_rate"]/parameters["num_lines"]/parameters["num_passes"]
                vols, ts = self.multi_line_dispense(spray_path=spray_length,
                                                    inc_path=increment,
                                                    _time=_time,
                                                    num_passes=parameters["num_passes"],
                                                    num_lines=parameters["num_lines"],
                                                    dispense_rate_ml=parameters["spray_flow_rate"],
                                                    ultrasonic_power=self.spray_generator_power,
                                                    pause_time=parameters["combustion_time"],
                                                    move_up_during_pause=self.move_up_during_pause,
                                                    air_flow_rate=parameters["air_flow_rate"])
            elif self.path_type == 'circle':
                cp = parameters['circle_params']
                cp['center'] = NozzlePoint(self.nozzle.get_current_point()) # use current location as center
                vols, ts = self.circle_dispense(center=cp['center'],
                                                radius=cp['radius'],
                                                num_vertices=cp['num_vertices'],
                                                num_passes=parameters["num_passes"],
                                                spray_volume=parameters["spray_volume"],
                                                spray_flow_rate=parameters["spray_flow_rate"],
                                                ultrasonic_power=self.spray_generator_power,
                                                pause_time=parameters["combustion_time"],
                                                height=spray_loc.z)
            sprayed_vol = sum(vols)
            spray_t = sum(ts)
            logger.info(f"Total sprayed volume:{abs(sprayed_vol)}")
            logger.info(f"Total spray time: {spray_t}")
            # std_dev = np.sqrt(self.mean_calculator.var/(self.mean_calculator.n-1))
            # std_dev =
            logger.info(f"Mean temperature during spray: {self.mean_calculator.mean} (standard dev.: {self.mean_calculator.std_dev}, {self.mean_calculator.n} data points)")
            spray_temp_mean = self.mean_calculator.mean
            spray_temp_std_dev = self.mean_calculator.std_dev
            self.mean_calculator.reset()
            #self.hot_plate.set_temp(self.min_temperature)
            self.hot_plate.set_temp(parameters['combustion_temp']) # this line keeps the hot plate at the set temperature

            """ Rinse """
            self.set_status_update("Post-cycle rinse")
            logger.info(f"Post-cycle rinse, will rinse {self.num_rinses} time(s), and fill syringe with {self.solvent_load_volume:.3f}.")
            self.refresh_solvent(rinse_volume=self.rinse_volume,
                                 num_rinses=self.num_rinses,
                                 load_volume=self.solvent_load_volume,
                                 flow_rate=self.rinse_flow_rate,
                                 generator_power=self.rinse_generator_power,
                                 home_motors=False)
            #self.ultrasonic_dip(repeats=5, period=1)
            self.nozzle.set_shroud_air_flow(100, type="%")  # turn the air on to convectively cool the nozzle
            time.sleep(self.wait_after_spraycoat)  # allow the sample to anneal on the hotplate, as well as for the nozzle to cool down with air for 5 mins
            self.nozzle.spray_off()

            """ Data organisation """
            return_dict = {}
            return_dict["message"] = "Spraycoated."
            return_dict["temp_mean"] = spray_temp_mean
            return_dict["temp_std_dev"] = spray_temp_std_dev
        else:
            return_dict = {}
            return_dict["message"] = "Spraycoating failed - vial out of position."
            return_dict["temp_mean"] = None
            return_dict["temp_std_dev"] = None

        """ Reset positions """
        logger.info(f"Returning to home position.")
        self.set_status_update("Post-cycle home")
        self.nozzle.move_to(point=NozzlePoint({"x": 0,
                                         "y": 0,
                                         "z": 0}, units="mm"),
                                         safe=True, wait_until_idle=True)
        self.transfer_vial(to_external_station=True)
        self.set_status_update("Idle")

        # return "Spraycoated.", spray_temp_mean
        return return_dict
        # do some file saves here or something.

    def get_status_update(self):
        return self._update_msg

    def set_status_update(self, msg):
        self._update_msg = msg

    def preheat(self, target_temp, temp_eps=5, ramp=10):
        self.hot_plate.go_to_temp(target_temp=target_temp,
                                  temp_eps=temp_eps,
                                  ramp=ramp,
                                  enable_air_cooling=self.use_air_blade)

    def add_to_preheat_queue(self, temp=None):
        try:
            self.preheat_manager.put(float(temp))
            return f"Temperature {temp} successfully added to preheat queue."
        except Exception as e:
            logger.info(f"Expected float-like argument temp, got {temp} instead")
            return f"Temperature {temp} could not be added to preheat queue."

    """ TO BE REMOVED: """
    def start_spray(self, speed=None, unit="mL", generator_power=50):
        pass

    def stop_spray(self):
        pass