"motors"#Python package imports
import tkinter as tk
from tkinter import filedialog
import json
import serial
import threading
from collections import defaultdict
import sys
import glob

#Zaber imports
from zaber_motion import Units
from zaber_motion.ascii import Connection
from zaber_motion.exceptions.connection_failed_exception import ConnectionFailedException

#Local imports
from .gui_view import GUIView
from motor_controller import MotorController, EmulatedMotorController
from hot_plate_controller import HotPlateController, EmulatedHotPlateController
from .tools import save_values, load_values
from .tools import motor_utils # motor movement functions
from .tools import hot_plate_utils

class GUIController():
    """
    This class will be the brains behind the GUI. It should take care of logic
    as well as send signals in response to GUI actions, but it should not be
    directly responsible for actuation.
    """
    def __init__(self, master) -> None:
        """
        Initialise the controller, and start the updating loop.

        Parameters:
            master - Parent to this widget. Will probably be the
                tk.Root object.
        """
        print(self.get_serial_ports())
        self.master = master

        self.controllers = {}
        # self.widgets = {} # holds all interactive widgets in self.view.
        self.info_threads = {}
        self.command_queue_dict = defaultdict(list)
        self.init_motors()
        self.init_hot_plate()
        self.init_gui()
        self.map_getters_to_vars()
        self.create_info_threads()
        self.update()

        self.master.mainloop()

    def update(self) -> None:
        """
        Place processes that need to be constantly updated in here.
        """
        self.update_info_threads()
        self.master.after(1000, self.update)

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
                print("Skipped!")

    def set_queue(self, key, func, arg):
        """
        Add a command to be run in the queue, keyed by device.

        Parameters:
            key - typically the device name. For example: "hot_plate"
            func - the function to be run
            arg - arguments to feed to func
        """
        self.command_queue_dict[key].append([func, arg])

    def create_info_threads(self):
        """
        Creates the first thread in self.info_threads.
        These will likely never be run, but are needed to check thread.is_alive
        in update_info_threads
        """
        #One for the motor controller
        key = "motors"
        self.info_threads[key] = threading.Thread(
                                 target=self.update_worker,
                                 args=(key,),
                                 daemon=True
                                 )

        #One for the hot plate
        key = "hot_plate"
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
        for func, arg in queue:
            func(arg)
        del self.command_queue_dict[key]

        #Update all info/data labels in the GUI with most recent info.
        set_get_pairs = self.background_update_map[key]
        for set_func, get_func in set_get_pairs:
            set_func(get_func())

    def map_getters_to_vars(self) -> None:
        """
        Generate mapping between updated GUI elements and info providers
        by their respective setter and getter functions.
        """
        self.background_update_map = {}
        motor_pairs = []
        w = self.view.widgets["motors"]
        c = self.controllers["motors"]
        #Update the controller with the unit.
        motor_pairs.append([c.set_units, self.view.get_zaber_unit])
        motor_pairs.append([self.view.display_motor_positions, c.get_positions])
        self.background_update_map["motors"] = motor_pairs

        hot_plate_pairs = []
        w = self.view.widgets["hot_plate"]
        c = self.controllers["hot_plate"]
        hot_plate_pairs.append([w.serial_number_var.set, c.get_serial_number])
        hot_plate_pairs.append([w.plate_temp_var.set, c.get_plate_temperature])
        hot_plate_pairs.append([w.probe_temp_var.set, c.get_probe_temperature])
        hot_plate_pairs.append([w.target_temp_var.set, c.get_target_temperature])
        hot_plate_pairs.append([w.target_ramp_var.set, c.get_target_ramp])
        hot_plate_pairs.append([w.timer_var.set, c.get_timer])
        hot_plate_pairs.append([w.unit_var.set, c.get_temp_units])
        self.background_update_map["hot_plate"] = hot_plate_pairs

        #need a function that takes no inputs, but returns positions in the
        #current selected unit.
        #axis.get_position returns in native units without args.
        #try tying a new method onto each axis class using types.MethodType?

    def init_hot_plate(self) -> None:
        """
        Start the connection to the hot plate. If no hot plate is detected,
        use an emulated hot plate.
        """
        try:
            self.controllers["hot_plate"] = HotPlateController()
        except Exception as e:
            print(e)
            print("Continuing using emulated hot plate controller.")
            self.controllers["hot_plate"] = EmulatedHotPlateController()


    def init_motors(self) -> None:
        """
        Start the Zaber connection, and initialise the motor controller.
        If no stages are connected, initialise an emulated motor controller.
        """
        try:
            connection = Connection.open_serial_port("/dev/ttyACM0")
            self.controllers["motors"] = MotorController(connection)
        except ConnectionFailedException as e:
            print(e)
            print("Continuing using emulated motor controller.")
            self.controllers["motors"] = EmulatedMotorController(num_devices=1, num_axes=5)

    def init_gui(self) -> None:
        """
        Initialise the GUI view, where all the visuals will be handled.
        Sets self.widgets to the list of widgets in the GUIView.
        Also connect all buttons within the GUI to control functions.
        """
        self.view = GUIView(self.master,
                            num_motors=self.controllers["motors"].get_num_axes(),
                            units=motor_utils.length_units
                            )
        self.set_gui_btn_commands()
        self.view.set_axis_names(motor_utils.get_axis_names(self.controllers["motors"]))

    def set_gui_btn_commands(self):

        #alias some commonly used lists for easier typing
        w = self.view.widgets

        #Take care of button mapping to function calls.
        #### Import location button
        w["save_btn"]["command"] = lambda w=w: save_values(w)
        w["load_btn"]["command"] = lambda w=w: load_values(w)

        #### Motor widgets
        c = self.controllers["motors"]
        for m in w["motors"]:
            m.pos_btn["command"] = lambda m=m, w=w, c=c: \
                                   motor_utils.motor_button_response(m, w, c, reverse=False, wait_until_idle=False)
            m.neg_btn["command"] = lambda m=m, w=w, c=c: \
                                   motor_utils.motor_button_response(m, w, c, reverse=True)
            m.move_abs_btn["command"] = lambda m=m, w=w, c=c: \
                                        motor_utils.move_absolute(m, w, c, wait_until_idle=False)
            m.stop_btn["command"] = lambda m=m, c=c: motor_utils.stop(m, c)
        w["move_abs_all_btn"]["command"] = lambda w=w, c=c: \
                                          motor_utils.move_absolute_all(w, c, wait_until_idle=False)
        w["motor_stop_all_btn"]["command"] = lambda w=w, c=c: \
                                             motor_utils.stop_all(w, c)

        ####Hot plate widget
        c = self.controllers["hot_plate"]
        q = self.command_queue_dict
        w["hot_plate"].set_target_temp_btn["command"] = lambda w=w, c=c, q=q : \
                                                        hot_plate_utils.set_target_temp(w, c, q)
        w["hot_plate"].set_target_ramp_btn["command"] = lambda w=w, c=c, q=q : \
                                                        hot_plate_utils.set_target_ramp(w, c, q)
        w["hot_plate"].set_timer_btn["command"] = lambda w=w, c=c, q=q : \
                                                  hot_plate_utils.set_timer(w, c, q)
        w["hot_plate"].set_unit_btn["command"] = lambda w=w, c=c, q=q : \
                                                 hot_plate_utils.set_unit_hot_plate(w, c, q)
        w["hot_plate"].stop_btn["command"] = lambda w=w, c=c, q=q : \
                                             hot_plate_utils.stop_hot_plate(w, c, q)
        w["hot_plate"].set_all_btn["command"] = lambda w=w, c=c, q=q : \
                                                hot_plate_utils.set_all(w, c, q)

    def get_serial_ports(self):
        """ Lists serial port names

            :raises EnvironmentError:
                On unsupported or unknown platforms
            :returns:
                A list of the serial ports available on the system
        """
        if sys.platform.startswith('win'):
            ports = ['COM%s' % (i + 1) for i in range(256)]
        elif sys.platform.startswith('linux') or sys.platform.startswith('cygwin'):
            # this excludes your current terminal "/dev/tty"
            ports = glob.glob('/dev/tty[A-Za-z]*')
        elif sys.platform.startswith('darwin'):
            ports = glob.glob('/dev/tty.*')
        else:
            raise EnvironmentError('Unsupported platform')

        result = []
        for port in ports:
            try:
                s = serial.Serial(port)
                s.close()
                result.append(port)
            except (OSError, serial.SerialException):
                pass
        return result
