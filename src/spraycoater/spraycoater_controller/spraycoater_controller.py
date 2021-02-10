import time
# from src.spraycoater.tools.dicts_lists import cavro_ports, \
#                               arduino_digital_device_to_id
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


try:
    from src.spraycoater.tools.dicts_lists import cavro_ports, \
                              arduino_digital_device_to_id
except ModuleNotFoundError as e:
    from spraycoater.tools.dicts_lists import cavro_ports, \
                              arduino_digital_device_to_id


class SpraycoaterController():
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
        self.ard = self._controllers["arduino"]
        self.cavro = self._controllers["cavro"]
        self.motors = self._controllers["motors"]
        self.init_nozzle()
        self.is_backdrawn = False
        self.last_backdraw_amount = 0

    def backdraw(self, amount=None, speed=None):
        """
        Performs a backdraw of a given amount.

        Args:
            amount : Dictionary with "value" and "unit" representing requested
                     backdraw volume.
            speed : Dictionary with "value" and "unit" representing requested
                    backdraw rate.
        """
        #TODO: move into pump wrapper.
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
        #TODO: move into pump wrapper.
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
        #TODO: move into pump wrapper.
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

    def draw_from_container(self, container_point=None, draw_volume=None):
        """
        Draws fluid from an open-top container. E.g. vial, petri dish, well plate.
        Positions nozzle above container, extends nozzle, and drops to pierce
        any seals that may have been placed before drawing fluid.

        Args:
            container_point: Point object describing the position that places
                             the nozzle directly above the container.
            draw_volume : Dictionary with "value" and "unit" describing volume
                          to draw from the container.
        """
        if container_point is None:
            raise ValueError("Got 'None' for container_point")
        if draw_volume is None:
            raise ValueError("Got 'None for draw_volume'")

        # Move to location above container, extend, and drop down.
        plus_z_buffer = spraycoater_maps["plus_z_buffer"]
        self.nozzle.move_to(point=container_point + plus_z_buffer, safe=True, wait_until_idle=True)
        self.nozzle.extend()
        self.nozzle.move_to(point=container_point, safe=False, wait_until_idle=True)

        #Draw the requested amount of fluid.
        self.draw_nozzle(draw_volume["value"], draw_volume["unit"])
        self.nozzle.retract()

    def drop_and_extend(self, drop_len, drop_unit):
        #TODO: move into nozzle wrapper.
        ard = self._controllers["arduino"]
        p = Point({"x": 0, "y": 0, "z": 0, "z1": 0, "z2": -float(drop_len)}, units=drop_unit)
        self.nozzle.move_by(p, safe=True)
        self.nozzle.extend()

    def draw_nozzle(self, volume, volume_unit, needle=True):
        ard = self._controllers["arduino"]
        self.cavro.move_valve(i=0,
                        valve_pos=cavro_ports["nozzle"])
        # extend nozzle.
        if needle == True:
            self.nozzle.extend()
            time.sleep(0.1)

        # fill syringe with requested volume
        try:
            speed_in_counts = self.cavro.get_in_counts(i=0, value=draw_speed["value"], prev_type=draw_speed["unit"])
            self.cavro.move_rel(i=0, val=volume, unit=volume_unit, speed_in_counts=speed_in_counts)
        except Exception as e:
            print(e)
        # retract nozzle.
        if needle == True:
            self.nozzle.retract()

    #@return_after_deco
    #@backdraw_deco
    def mist(self, volume, volume_unit, speed=0.1, gen_power=50, airflow="Air Off", return_after=False, wait=True):
        #speed in mL/s
        ard = self._controllers["arduino"]
        # move pump to nozzle port.
        self.cavro.move_valve(i=0,
                        valve_pos=cavro_ports["nozzle"])
        time.sleep(0.1)

        if airflow == "Air On":
            ard.set_low(id=arduino_digital_device_to_id["air_solenoid"])

        #Activate trigger
        self.nozzle.trigger_on()
        self.nozzle.set_generator_power(type="%", power=gen_power)

        self.cavro.set_speed(0, speed_in_ml=speed)
        # Attempt to expel requested volume
        try:
            self.cavro.move_rel(i=0, val=-volume, unit=volume_unit, wait=wait)
        except Exception as e:
            print(e)
        #Deactivate trigger
        self.nozzle.trigger_off()

        if airflow == "Air On":
            ard.set_high(id=arduino_digital_device_to_id["air_solenoid"])

    def start_spray(self, speed=None, unit="mL", power=50):
        """
        Begin spraying with given pump speed.
        """
        ard = self._controllers["arduino"]
        if speed is None:
            mist_speed_counts = self.cavro.get_in_counts(i=0, value=mist_speed["value"], prev_type=mist_speed["unit"])
        else:
            mist_speed_counts = self.cavro.get_in_counts(i=0, value=speed, prev_type=unit)

        self.cavro.move_valve(i=0,
                        valve_pos=cavro_ports["nozzle"])

        # Activate trigger
        self.nozzle.trigger_on()
        self.nozzle.set_generator_power(power, type="%")

        time.sleep(0.1)

        # Start pump
        try:
            self.cavro.move_abs(i=0, val=0, unit="mL", speed_in_counts=mist_speed_counts, wait=False)
        except Exception as e:
            print(e)

    def start_pump(self, speed=None, unit="mL"):
        """
        Begin spraying with given pump speed.
        """
        #TODO: move into pump wrapper
        ard = self._controllers["arduino"]
        if speed is None:
            mist_speed_counts = self.cavro.get_in_counts(i=0, value=mist_speed["value"], prev_type=mist_speed["unit"])
        else:
            mist_speed_counts = self.cavro.get_in_counts(i=0, value=speed, prev_type=unit)

        self.cavro.move_valve(i=0,
                        valve_pos=cavro_ports["nozzle"])

        time.sleep(0.1)

        try:
            self.cavro.move_abs(i=0, val=0, unit="mL", speed_in_counts=mist_speed_counts, wait=False)
            print("vel in counts:", self.pump.cavro_list[0].velocity_counts)
        except Exception as e:
            print(e)

    def stop_spray(self, stop_gen=True):
        ard = self._controllers["arduino"]
        # Stop the pump
        self.cavro.stop(0)
        # Stop the generator
        if stop_gen:
            self.nozzle.trigger_off()
            self.nozzle.set_generator_power()

    def stop_pump(self):
        # Move into pump wrapper
        # Stop the pump
        self.cavro.stop(0)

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

    def move_to_slide(self, id):
        #TODO: move to nozzle wrapper?
        p = spraycoater_maps["slide_locations"][id]
        self.nozzle.move_to(point=p, safe=True)

    def move_to_tray(self, id):
        #TODO: move to nozzle wrapper?
        p = spraycoater_maps["sample_trays"][id]
        self.nozzle.move_to(point=p, safe=True)

    def draw_sample(self, id=1, volume=0, volume_unit="mL"):
        """
        Draws from the sample tray with indexed by id, with i = [1 .. 5]
        """
        slide_locs = spraycoater_maps["slide_locations"]
        sample_trays = spraycoater_maps["sample_trays"]
        if id not in sample_trays.keys():
            raise ValueError(f"Sample ID should be one of {sample_trays.keys()}.")
        else:
            # move to the sample tray
            sample_loc = sample_trays[id]
            self.nozzle.move_to(point=sample_loc, safe=True, wait_until_idle=True)
            # draw some amount of sample
            self.draw_nozzle(volume, volume_unit, return_after=False)
            # valve should be at nozzle, backdraw.
            self.backdraw()

    # @backdraw_deco
    def dispense_to_slide(self, id, volume, volume_unit):
        """
        Dispense a certain volume to slide by id, with id = [0 .. 2]
        No movement during dispense
        """
        slide_locs = spraycoater_maps["slide_locations"]
        loc = slide_locs[id]
        self.nozzle.move_to(point=loc, safe=True, wait_until_idle=True)
        self.mist(volume, volume_unit, return_after=False)

    # @backdraw_deco
    def dispense_and_move(self, path, _time=1, dispense_rate=None, unit="mL"):
        """
        Relative move during dispense, given a path, time to complete movement, and dispense rate.
        """
        # Set motor speeds.
        axis_order = spraycoater_maps["axis_order"]
        axes = ["x", "y"]
        prev_speed_units = self.motors.get_units()
        prev_speeds = self.motors.get_speeds()
        for ax in axes:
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
        slide_locs = spraycoater_maps["slide_corners"]
        offset = Point({ # Offset to get to top centre of slide
                "x": 2.54/2,
                "y": -1,
                "z": 0,
                "z1": 0,
                "z2": 0}, units="cm")
        for slide_loc in slide_locs:
            loc = slide_loc + offset
            self.nozzle.move_to(point=loc, safe=True, wait_until_idle=True)
            # now at top centre of slide, begin dispense.
            self.dispense_and_move(path, _time, dispense_rate, unit)

    def multi_line_dispense(self, inc_path, spray_path, _time=0,
                            z_height=0, z_unit="cm",
                            z2_height=0, z2_unit="cm", num_lines=0,
                            dispense_rate=None, dispense_unit="mL"):
        """
        Assume that the slide is at already at the initial starting location.
        """
        # Save the initial location so we can find offsets.
        init_loc = self.nozzle.get_positions(units="cm")
        init_point = Point(init_loc, units="cm")
        for i in range(num_lines):
            path_start = i*inc_path
            path_start += init_point
            _spray_path = spray_path
            if i % 2 == 1:
                path_start += spray_path
                _spray_path = -spray_path

            print(f"Starting on line {i} at {path_start}")
            self.nozzle.move_to(point=path_start, safe=False, wait_until_idle=True) # move to start of line
            self.nozzle.move_abs(axes=["z","z2"], # move to correct z_heights
                          locs=[z_height,z2_height],
                          units=[z_unit,z2_unit],
                          wait_until_idle=True)
            self.dispense_and_move(_spray_path, _time, dispense_rate, dispense_unit)
            print(f"Starting on line {i} at {path_start}")

        self.nozzle.move_to(point=init_point)

    def load_new_solvent(self, load_volume=None, _rinse_volume=None, waste_tray_id=None, num_flushes=1):  # before running this script, switch tube in back to new solvent vial
        if load_volume is None:
            load_volume = rinse_load_volume
        if _rinse_volume is None:
            _rinse_volume = rinse_volume
        if waste_tray_id is None:
            waste_tray_id = sample_tray_ids["waste"]
        rinse_loc = spraycoater_maps["sample_trays"][waste_tray_id]
        self.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
        # home pumps
        self.cavro.home(0)
        for i in range(num_flushes):
            # load 1.5mL water from solvent vial
            self.cavro.load_solvent(0, rinse_volume["value"], rinse_volume["unit"], return_after=True)
            # dispense 1.5ml
            self.mist(rinse_volume["value"], rinse_volume["unit"], speed=rinse_volume["unit"])
        self.cavro.load_solvent(0, load_volume["value"], load_volume["unit"], return_after=True)

    def linear_pattern_spray(self, len, dx, n_lines, n_passes, _time, flowrate, power, pause):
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

    def linear_pattern_spray_speed(self, line_len, dx, n_lines, n_passes, nozzle_speed,
                                   flowrate, power, line_pause, pass_pause):
        # this function sprays back and forth in a vertical pattern
        #   line_len    = the length of the pattern in mm
        #   dx          = the incremental distance between each spray pass in mm
        #   n_lines     = the number of vertical lines in the pattern
        #   n_passes    = the number of times the pattern repeats and passes over itself
        #   nozzle_speed = speed of the nozzle as it passes over the substrate in mm/s
        #   flowrate    = the flow rate of spray in mL/s
        #   power       = the power of the ultrasonicator in % from max (50% = 3 watts)
        #   line_pause  = time paused between passes. To allow for combustion to happen
        #   pass_pause  = time pause between lines. To allow for combustion to happen

        requested_vol = flowrate*line_len*n_lines*n_passes/nozzle_speed

        increment = Point({  # incremental distance between each spray pass
            "x": dx}, units="mm")

        if n_lines % 2 == 0:  # is even
            return_path = Point({  # path of spray movement
                "x": -1*dx*(n_lines-1)}, units="mm")
        else:  # is odd
            return_path = Point({  # path of spray movement
                "x": -1*dx*(n_lines-1),
                "y": len}, units="mm")

        # m = self._controllers["motors"]
        # pump = self._controllers["cavro"]
        axis_order = spraycoater_maps["axis_order"]
        prev_speed_units = self.motors.get_units()
        prev_speeds = self.motors.get_speeds()
        axes = ["x", "y"]
        for ax in axes:
            self.motors.set_speed(id=axis_order[ax], speed=nozzle_speed, unit="mm")

        # Activate ultrasonic generator
        self.nozzle.trigger_on()
        self.nozzle.set_generator_power(power, type="%")
        # activate air solenoid
        self.nozzle.air_on()

        sprayed_vol = 0
        spray_t = 0
        for k in range(n_passes):
            j = -1
            for i in range(n_lines):
                spray_path = Point({  # path of spray movement
                    "y": j*line_len}, units="mm")

                # dispense_vol, dispense_t = self.dispense_and_move(spray_path, _time, flowrate, "mL")
                # dispense and move
                cavro_count_before = self.cavro.cavro_list[0].volume_ml
                self.start_pump(flowrate, unit="mL")
                t0 = time.time()
                self.nozzle.move_by(point=spray_path, safe=False, wait_until_idle=False)
                # wait until motion stops
                self.nozzle.wait_until_idle()
                self.stop_pump()
                t1 = time.time()
                cavro_volume_change = self.cavro.cavro_list[0].volume_ml - cavro_count_before
                cavro_pump_time = t1 - t0

                spray_t = spray_t + cavro_pump_time
                sprayed_vol = sprayed_vol + cavro_volume_change

                if i < n_lines-1:
                    if line_pause > 0:
                        time.sleep(line_pause)
                    self.nozzle.move_by(increment, safe=False)
                j = j*-1
            self.nozzle.move_by(return_path, safe=False, wait_until_idle=True)
            if k < n_passes-1:
                time.sleep(pass_pause)

        self.stop_pump()
        self.nozzle.air_off()
        self.nozzle.set_generator_power(0, type="%")
        self.nozzle.trigger_off()

        for ax in axes:
            self.motors.set_speed(id=axis_order[ax], speed=prev_speeds[ax], unit=prev_speed_units[ax])

        spray_flowrate = sprayed_vol / spray_t
        return sprayed_vol, spray_t, spray_flowrate


    def random_within_circle(self, radius):
        #  Takes a random point within a circle of radius r and outputs x,y coordinates
        # radius is the radius of boundary in mm
        from random import random
        from math import cos
        from math import sin

        # random angle and radius
        theta = random() * 2 * 3.14159
        r = random() * radius

        # convert to x,y coordinate
        x = r * cos(theta)
        y = r * sin(theta)

        random_point_circle = Point({
            "x": x,
            "y": y}, units="mm")

        return random_point_circle

    def spray_script(self):


        # this script draws 100uL from 3 different 96 well plate locations and sprays it on 3 glass slides, rinsing between draws

        # define pattern parameters
        len = 30            # the length of the pattern in mm
        width = 12  # the width of the pattern in mm
        num_passes = 3      # the number of spray passes
        dx = width / num_passes  # the incremental distance between each spray pass in mm

        # define spray parameters
        volume = 30  # amount of spray deposited
        flowrate = 0.0015   # the flow rate of spray in mL/s
        t = volume/flowrate/num_passes/1000  # the amount of time sprayed per pass in seconds
        h = 20              # height above sample in mm
        power = 127          # power of ultrasonic generator in PWM value (0-255). 127 = 3 Watts
        air_pressure = 4    # manual adjustment of air pressure in the nozzle in psi (as read manually by the gauge)

        # define 96 well plate indexing (index from 0,0 in the bottom left corner)
        x_index = 1
        y_index = 10
        # if run/9 <= 1:
        #     x_index = 6
        #     y_index = run-1
        # else:
        #     x_index = 7
        #     y_index = run-10


        # set up script
        cavro = self._controllers["cavro"]
        ard = self._controllers["arduino"]
        slide_locs = spraycoater_maps["slide_corners"]
        rinse_loc = spraycoater_maps["sample_trays"][5]
        sponge_loc = spraycoater_maps["sponge location"]
        well1 = Point({  # H12
            "x": 98,  # column 6
            "y": -163,
            "z": -75,
            "z1": 0,
            "z2": -100}, units="mm")
        dx_well = Point({  # space between wells
            "x": 9}, units="mm")
        dy_well = Point({  # space between wells
            "y": 9}, units="mm")
        up = Point({  # upwards motion
            "z": 20}, units="mm")

        # pattern coordinates from the top left of the slide

        pattern_startx = 12.7 - width/2  # half the width of the slide minus half the pattern width
        pattern_starty = 6

        # begin movement by rinsing
        #self.load_new_solvent(waste_num=5, num_flushes=1)
        self.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
        # draw from h2o vial so there is now ~1.5mL in
        self.cavro.load_solvent(0, 0.5, "mL", return_after=True)
        # rinse 0.5 mL
        self.mist(0.5, "mL", speed=0.2, return_after=False, wait=True)

        # wipe off tip on sponge
        random_offset = self.random_within_circle(20)
        self.nozzle.move_to(point=sponge_loc+random_offset, safe=True, wait_until_idle=True)
        # create 25uL air gap with backing solvent
        self.nozzle.move_to(point=sponge_loc + up, safe=False, wait_until_idle=False)
        self.draw_nozzle(0.025, "mL", stay_retracted=True)
        # move to 96 well plate positions
        well_loc = well1 + x_index * dx_well + y_index * dy_well
        self.nozzle.move_to(point=well_loc + up, safe=True, wait_until_idle=True)
        self.nozzle.extend()
        self.nozzle.move_to(point=well_loc, safe=False, wait_until_idle=True)
        self.draw_nozzle(0.12, "mL")

        for slide_loc in slide_locs:

            # move to slide location
            spray_loc = slide_loc
            spray_loc.p["x"] = spray_loc.p["x"] + pattern_startx/10
            spray_loc.p["y"] = spray_loc.p["y"] - pattern_starty/10
            spray_loc.p["z2"] = (79-h)/-10
            print(spray_loc)
            self.nozzle.move_to(point=spray_loc, safe=True, wait_until_idle=True)
            # now at top centre of slide, begin dispense.
            ard.set_low(id=arduino_digital_device_to_id["air_solenoid"])
            self.linear_pattern_spray(len, dx, num_passes, t, flowrate, power)
            ard.set_high(id=arduino_digital_device_to_id["air_solenoid"])

        # finished dispensing. Go to rinse location
        self.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
        # draw from h2o vial so there is now ~1.5mL in
        self.cavro.load_solvent(0, 0.5, "mL", return_after=True)
        # rinse 0.5 mL
        self.mist(0.5, "mL", speed=0.2, return_after=False, wait=True)

    def perform_spraycoat(self):
        return "SPRAYCOATING NOW"
