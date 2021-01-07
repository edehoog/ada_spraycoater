#Python package imports
import json
import serial
import threading
from collections import defaultdict
import sys
import glob
import pygame

#Zaber imports
from zaber_motion import Units
from zaber_motion.ascii import Connection
from zaber_motion.exceptions.connection_failed_exception import ConnectionFailedException

#Local imports
from .gui_view import GUIView
from central_controller import CentralController
from .tools import save_values, load_values
from .tools import motor_utils # motor movement functions
from .tools import hot_plate_utils
from .tools import nidaq_utils
from .tools import arduino_utils
from .tools import peristaltic_utils
from .tools import cavro_utils
from .tools import spraycoater_utils
from .tools import dualshock_utils
from PyQt5.QtCore import QTimer

class GUIController(CentralController):
    """
    This class will be the brains behind the GUI. It should take care of logic
    as well as send signals in response to GUI actions, but it should not be
    directly responsible for actuation.
    """
    def __init__(self, master) -> None:
        """
        Initialise the controller, and start the updating loop.

        Parameters:
            master - Parent to this widget. A QWidget.
        """
        self.master = master

        self.info_threads = {}
        self.command_queue_dict = defaultdict(list)
        CentralController.__init__(self)
        self.init_all()

        self.init_gui()
        self.map_set_to_get()
        self.create_info_threads()
        self.joystick = None
        self.init_joystick()

        self.update_timer_interval = 50
        self.timer = QTimer(master)
        self.timer.timeout.connect(self.update)
        self.timer.start(self.update_timer_interval)

        self.dualshock_interval = 200
        self.dualshock_timer = QTimer()
        self.dualshock_timer.timeout.connect(self.update_dualshock)
        self.dualshock_timer.start(self.dualshock_interval)


    def get_dualshock_events(self):
        events = pygame.event.get()
        q = self.command_queue_dict
        c = self.controllers
        # w = self.view.widgets
        sc_widget = self.view.widgets["spraycoater"]
        if not sc_widget.controller_widget.isHidden():
            for event in events:
                if event.type == pygame.JOYAXISMOTION:
                    dualshock_utils.joystick_axis_response(self.joystick, event, c, q)
                elif event.type == pygame.JOYBUTTONDOWN:
                    dualshock_utils.joystick_button_press_response(self.joystick, event, c, q)
                elif event.type == pygame.JOYBUTTONUP:
                    dualshock_utils.joystick_button_release_response(self.joystick, event, c, q)
                elif event.type == pygame.JOYHATMOTION:
                    dualshock_utils.joystick_dpad_response(self.joystick, event, c, q)

    def update_dualshock(self):
        if self.joystick is not None:
            self.get_dualshock_events()
        # self.get_dualshock_events()
        self.dualshock_timer.setInterval(self.dualshock_interval)

    def init_joystick(self):
        # pygame.init()
        try:
            pygame.joystick.init() # To be able to read joystick inputs
            pygame.display.init() # To be able to use events.
            # pygame.video.init()
            self.joystick = pygame.joystick.Joystick(0)
            self.joystick.init()
        except Exception as e:
            print(e)
            self.joystick = None

    def update(self) -> None:
        """
        Place processes that need to be constantly updated in here.
        """
        self.update_info_threads()
        self.timer.setInterval(self.update_timer_interval)

    def update_info_threads(self):
        """
        Run through the dictionary of lists, and start all update threads that
        get info if they are not currently running.
        Threads can only be run one time, so a new, identical thread
        needs to be created.
        Note that this makes one thread per station, not one thread per element
        that requires updates.
        For example, one thread spawns to interactive with hot plate.
        Hot plate uses serial comms, so more threads doesn't speed it up. Need
        to wait for previous comms to finish before performing other actions.
        Intended to handle 1 thread per peripheral device.
        """
        for key, thread in self.info_threads.items():
            if not thread.is_alive():
                self.info_threads[key] = threading.Thread(
                                  target=self.update_worker,
                                  args=(key,),
                                  daemon=True
                                  )
                self.info_threads[key].start()
            else:
                pass

    def create_info_threads(self):
        """
        Creates the first thread in self.info_threads.
        These will likely never be run, but are needed to check thread.is_alive
        in update_info_threads
        """
        for key in self.controllers.keys():
            self.info_threads[key] = threading.Thread(
                target=self.update_worker,
                args=(key,),
                daemon=True
            )

    def update_worker(self, key):
        """
        Function that updates data labels on GUI, as well as runs get/set functions.
        This is typically only called by a thread.

        Parameters:
            key - string identifying what this worker is working on.
                  For example, "hot_plate" will key into the self.background_update_map
                  and self.setter_threads, so that the appropriate update
                  functions can be run.
            set_get_pairs - a list which maps variable setter functions to their respective
                             getter functions, for example the measured
                             temperature GUI element set() to the get_temperature()
                             function.
        """
        #Look through the command queue for this key and perform all queued commands.
        queue = self.command_queue_dict[key]
        while queue:
            func, arg, kwarg = queue.pop(0)
            try:
                func(*arg, **kwarg)
            except Exception as e:
                print(e)
        del self.command_queue_dict[key]

        #Update all info/data labels in the GUI with most recent info.
        set_get_pairs = self.background_update_map[key]
        for set_func, get_func in set_get_pairs:
            set_func(get_func())

    def map_set_to_get(self) -> None:
        """
        Generate mapping between updated GUI elements and info providers
        by their respective setter and getter functions.
        """
        self.background_update_map = defaultdict(list)

        peristaltic_pairs = []
        c = self.controllers["peristaltic"]
        w = self.view.widgets["peristaltic"]
        peristaltic_pairs.append([w.update_mode, c.get_mode_settings])
        peristaltic_pairs.append([w.update_rpm, c.get_rpm_settings])
        peristaltic_pairs.append([w.update_direction, c.get_direction_settings])
        peristaltic_pairs.append([w.update_volume, c.get_volume_settings])
        peristaltic_pairs.append([w.update_time, c.get_time_settings])
        peristaltic_pairs.append([w.update_pause, c.get_pause_settings])
        peristaltic_pairs.append([w.update_cycles, c.get_cycles_settings])
        self.background_update_map["peristaltic"] = peristaltic_pairs

        nidaq_pairs = []
        c = self.controllers["nidaq"]
        nidaq_pairs.append([c.save_measurement, c.take_temp_measurement])
        # nidaq_pairs.append([c.save_measurement, c.take_current_measurement])
        nidaq_pairs.append([self.view.widgets["nidaq"].plot, c.get_data])
        self.background_update_map["nidaq"] = nidaq_pairs

        motor_pairs = []
        w = self.view.widgets["motors"]
        c = self.controllers["motors"]
        #Update the controller with the unit.
        motor_pairs.append([self.view.widgets["motors"].display_motor_positions, c.get_positions])
        motor_pairs.append([self.view.widgets["motors"].display_motor_busy, c.get_busy_list])
        motor_pairs.append([self.view.widgets["motors"].display_motor_units, c.get_units])
        motor_pairs.append([self.view.widgets["motors"].display_motor_speeds, c.get_speeds])
        self.background_update_map["motors"] = motor_pairs

        hot_plate_pairs = []
        w = self.view.widgets["hot_plate"]
        c = self.controllers["hot_plate"]
        hot_plate_pairs.append([w.serial_number_display.setText, c.get_serial_number])
        hot_plate_pairs.append([w.plate_temp_display.setText, c.get_plate_temperature])
        hot_plate_pairs.append([w.probe_temp_display.setText, c.get_probe_temperature])
        hot_plate_pairs.append([w.current_target_temp_display.setText, c.get_target_temperature])
        hot_plate_pairs.append([w.current_target_ramp_display.setText, c.get_target_ramp])
        hot_plate_pairs.append([w.timer_display.setText, c.get_timer])
        hot_plate_pairs.append([w.unit_display.setText, c.get_temp_units])
        self.background_update_map["hot_plate"] = hot_plate_pairs

    def init_gui(self) -> None:
        """
        Initialise the GUI view, where all the visuals will be handled.
        Sets self.widgets to the list of widgets in the GUIView.
        Also connect all buttons within the GUI to control functions.
        GUI takes in a bunch of keywords for initializing elements.
        """
        initial_nidaq_data_len = len(self.controllers["nidaq"].saved_data[list(self.controllers["nidaq"].tasks.keys())[0]]["measurement"])
        self.view = GUIView(self.master,
                            num_motors=self.controllers["motors"].get_num_axes(),
                            motor_axis_names=self.controllers["motors"].get_axis_names(),
                            motor_axis_types=self.controllers["motors"].get_axis_types(),
                            # motor_axis_names=motor_utils.get_axis_names(self.controllers["motors"]),
                            task_keys=list(self.controllers["nidaq"].tasks.keys()),
                            nidaq_data_len=initial_nidaq_data_len,
                            num_relays=8,
                            num_peristaltic_channels=4,
                            num_cavro_pumps=2
                            )
        self.set_gui_btn_commands()

    def set_gui_btn_commands(self):
        """
        Connect all the gui buttons to the functions that they should trigger.
        """
        #alias some commonly used lists for easier typing
        w = self.view.widgets
        #Take care of button mapping to function calls.
        #### Import location button

        self.view.actions["save"].triggered.connect(lambda: save_values(self.view.widgets, self.master))
        self.view.actions["load"].triggered.connect(lambda: load_values(self.view.widgets, self.master))

        #### Motor and relays should be well-timed, don't let control of those go to side threads. Maybe will change later if it gets too complicated.
        #### Motor widgets
        c = self.controllers["motors"]
        q = self.command_queue_dict
        for m in w["motors"].motor_widgets:
            # Not entirely sure why, but giving the lambda a single positional argument
            # prevents scoping issues. Without "dummy", m would always be the last motor widget,
            # c would be the hot plate controller, etc. Adding the dummy variable
            # forces the connect to act on the arguments as given, rather than only connecting when clicked() is called.
            m.home_btn.clicked.connect(lambda dummy, m=m, w=w, c=c, q=q: \
                                       motor_utils.home_btn_response(m, c, q))
            m.pos_btn.clicked.connect(lambda dummy, m=m, w=w, c=c, q=q: \
                                      motor_utils.motor_button_response(m, w, c, q, reverse=False, wait_until_idle=False))
            m.neg_btn.clicked.connect(lambda dummy, m=m, w=w, c=c, q=q: \
                                      motor_utils.motor_button_response(m, w, c, q, reverse=True))
            m.move_abs_btn.clicked.connect(lambda dummy, m=m, w=w, c=c, q=q: \
                                           motor_utils.move_absolute(m, w, c, q, wait_until_idle=False))
            m.stop_btn.clicked.connect(lambda dummy, m=m, c=c, q=q: motor_utils.stop(m, c, q))
            m.length_scale_set_btn.clicked.connect(lambda dummy, m=m, c=c, q=q: motor_utils.set_length_scale(m, c, q))
            m.speed_set_btn.clicked.connect(lambda dummy, m=m, c=c, q=q: motor_utils.set_speed(m, c, q))
        w["motors"].set_all_btn.clicked.connect(lambda dummy, q=q: w["motors"].set_all())
        w["motors"].move_abs_all_btn.clicked.connect(lambda dummy, q=q: \
                                              motor_utils.move_absolute_all(self.view.widgets, self.controllers["motors"], q, wait_until_idle=False))
        w["motors"].stop_all_btn.clicked.connect(lambda dummy, q=q: \
                                                motor_utils.stop_all(self.view.widgets, self.controllers["motors"], q))
        w["motors"].home_all_btn.clicked.connect(lambda dummy, q=q: \
                                                motor_utils.home_all_btn_response(self.controllers["motors"], q))

        #### Ismatec peristaltic pump widget
        c = self.controllers["peristaltic"]
        q = self.command_queue_dict
        for channel in w["peristaltic"].channels.values():
            channel.rate_btn.clicked.connect(lambda dummy, channel=channel, c=c, q=q: \
                                             peristaltic_utils.set_rate_button_response(channel, c, q))
            channel.start_btn.clicked.connect(lambda dummy, channel=channel, c=c, q=q: \
                                              peristaltic_utils.start_button_response(channel, c, q))
            channel.stop_btn.clicked.connect(lambda dummy, channel=channel, c=c, q=q: \
                                              peristaltic_utils.stop_button_response(channel, c, q))
            channel.direction_btn.clicked.connect(lambda dummy, channel=channel, c=c, q=q: \
                                              peristaltic_utils.direction_button_response(channel, c, q))
            channel.direction_btn.clicked.connect(lambda dummy, channel=channel, c=c, q=q: \
                                              peristaltic_utils.direction_button_response(channel, c, q))
            channel.mode_btn.clicked.connect(lambda dummy, channel=channel, c=c, q=q: \
                                             peristaltic_utils.mode_button_response(channel, c, q))
            channel.volume_btn.clicked.connect(lambda dummy, channel=channel, c=c, q=q: \
                                             peristaltic_utils.volume_button_response(channel, c, q))
            channel.time_btn.clicked.connect(lambda dummy, channel=channel, c=c, q=q: \
                                                   peristaltic_utils.time_button_response(channel, c, q))
            channel.pause_btn.clicked.connect(lambda dummy, channel=channel, c=c, q=q: \
                                                 peristaltic_utils.pause_button_response(channel, c, q))
            channel.cycles_btn.clicked.connect(lambda dummy, channel=channel, c=c, q=q: \
                                                  peristaltic_utils.cycles_button_response(channel, c, q))
        w["peristaltic"].start_all_btn.clicked.connect(lambda dummy, c=c, q=q: \
                                          peristaltic_utils.start_all_button_response(c, q))
        w["peristaltic"].stop_all_btn.clicked.connect(lambda dummy, c=c, q=q: \
                                          peristaltic_utils.stop_all_button_response(c, q))
        w["peristaltic"].set_all_btn.clicked.connect(lambda dummy, w=self.view.widgets["peristaltic"],c=c, q=q: \
                                          peristaltic_utils.set_all_button_response(w, c, q))

        #### Arduino widget - buttons for relays.
        c = self.controllers["arduino"]
        q = self.command_queue_dict
        for r in w["arduino"].relays:
            r.set_push_btn.clicked.connect(lambda dummy, r=r, w=w, c=c, q=q: \
                                            arduino_utils.set_button_response(r, w, c, q))
        for p in w["arduino"].pwms:
            p.set_push_btn.clicked.connect(lambda dummy, p=p, w=w, c=c, q=q: \
                                            arduino_utils.pwm_set_button_response(p, w, c, q))
        w["arduino"].set_all_btn.clicked.connect(lambda dummy, w=w, c=c, q=q: \
                                                 arduino_utils.set_all_button_response(w, c, q))

        ####Hot plate widget
        c = self.controllers["hot_plate"]
        q = self.command_queue_dict
        w["hot_plate"].set_target_temp_btn.clicked.connect(lambda: \
                                                        hot_plate_utils.set_target_temp(self.view.widgets, self.controllers["hot_plate"], q))
        w["hot_plate"].set_target_ramp_btn.clicked.connect(lambda: \
                                                        hot_plate_utils.set_target_ramp(self.view.widgets, self.controllers["hot_plate"], q))
        w["hot_plate"].set_timer_btn.clicked.connect(lambda: \
                                                  hot_plate_utils.set_timer(self.view.widgets, self.controllers["hot_plate"], q))
        w["hot_plate"].set_unit_btn.clicked.connect(lambda: \
                                                 hot_plate_utils.set_unit_hot_plate(self.view.widgets, self.controllers["hot_plate"], q))
        w["hot_plate"].stop_btn.clicked.connect(lambda: \
                                             hot_plate_utils.stop_hot_plate(self.view.widgets, self.controllers["hot_plate"], q))
        # w["hot_plate"].set_all_btn.clicked.connect(lambda: \
        #                                         hot_plate_utils.set_all(self.view.widgets, self.controllers["hot_plate"], q))
        w["hot_plate"].set_all_btn.clicked.connect(lambda dummy, q=q: w["hot_plate"].set_all)

        #### NIDAQ widget
        q = self.command_queue_dict
        w["nidaq"].plot_button.clicked.connect(lambda: \
                                                nidaq_utils.set_plot_data_length(self.view.widgets, self.controllers["nidaq"], q))

        #### Tecan Cavro widget
        q = self.command_queue_dict
        c = self.controllers["cavro"]
        for cavro in w["cavros"]:
            cavro.home_btn.clicked.connect(lambda dummy, cavro=cavro, w=w, c=c, q=q: \
                                       cavro_utils.home_btn_response(cavro, c, q))
            cavro.pos_btn.clicked.connect(lambda dummy, cavro=cavro, w=w, c=c, q=q: \
                                      cavro_utils.cavro_button_response(cavro, w, c, q, reverse=False))
            cavro.neg_btn.clicked.connect(lambda dummy, cavro=cavro, w=w, c=c, q=q: \
                                              cavro_utils.cavro_button_response(cavro, w, c, q, reverse=True))
            cavro.move_abs_btn.clicked.connect(lambda dummy, cavro=cavro, w=w, c=c, q=q: \
                                           cavro_utils.move_absolute(cavro, w, c, q, wait_until_idle=False))
            cavro.speed_set_btn.clicked.connect(lambda dummy, cavro=cavro, w=w, c=c, q=q: \
                                            cavro_utils.set_speed(cavro, w, c, q))
            cavro.stop_btn.clicked.connect(lambda dummy, cavro=cavro, c=c, q=q: cavro_utils.stop(cavro, c, q))
            cavro.purge_btn.clicked.connect(lambda dummy, cavro=cavro, c=c, q=q: cavro_utils.purge_to_waste(cavro, c, q))
            cavro.rinse_btn.clicked.connect(lambda dummy, cavro=cavro, c=c, q=q: cavro_utils.rinse(cavro, c, q))
            cavro.load_solvent_btn.clicked.connect(lambda dummy, cavro=cavro, c=c, q=q: cavro_utils.load_solvent(cavro, c, q))
            cavro.valve_set_btn.clicked.connect(lambda dummy, cavro=cavro, c=c, q=q: cavro_utils.move_valve(cavro, c, q))

        #### Spraycoater widget
        q = self.command_queue_dict
        c = self.controllers["spraycoater"]
        sc_widget = w["spraycoater"]
        w["spraycoater"].draw_nozzle_btn.clicked.connect(lambda dummy, sc=sc_widget, c=c, q=q: spraycoater_utils.draw_nozzle(sc, c, q))
        w["spraycoater"].mist_btn.clicked.connect(lambda dummy, sc=sc_widget, c=c, q=q: spraycoater_utils.spray_mist(sc, c, q))
        w["spraycoater"].drop_and_extend_btn.clicked.connect(lambda dummy, sc=sc_widget, c=c, q=q: spraycoater_utils.drop_and_extend(sc, c, q))
        for btn in w["spraycoater"].slide_loc_btns:
            btn.clicked.connect(lambda dummy, id=btn.id, sc=sc_widget, c=c, q=q: spraycoater_utils.move_to_slide(id, sc, c, q))
        for btn in w["spraycoater"].sample_loc_btns:
            btn.clicked.connect(lambda dummy, id=btn.id, sc=sc_widget, c=c, q=q: spraycoater_utils.move_to_tray(id, sc, c, q))
        w["spraycoater"].dispense_and_move_btn.clicked.connect(lambda dummy, sc=sc_widget, c=c, q=q: spraycoater_utils.dispense_and_move(sc, c, q))
        w["spraycoater"].dispense_on_all_btn.clicked.connect(lambda dummy, sc=sc_widget, c=c, q=q: spraycoater_utils.dispense_on_all(sc, c, q))

        #### Spraycoater multiline sub-widget
        w["spraycoater"].multi_line_btn.clicked.connect(lambda dummy, sc=sc_widget, c=c, q=q: spraycoater_utils.open_multi_line_setup(sc, c, q))
        w["spraycoater"].multi_line_widget.accept_btn.clicked.connect(lambda dummy, sc=sc_widget, c=c, q=q: spraycoater_utils.multi_line_dispense(sc, c, q))

        w["spraycoater"].controller_btn.clicked.connect(lambda dummy, sc=sc_widget, c=c, q=q: spraycoater_utils.open_controller_window(sc, c, q))
