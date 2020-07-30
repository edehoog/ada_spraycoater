#Python package imports
import tkinter as tk
from tkinter import filedialog
import json
import serial
import threading
from collections import defaultdict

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
        self.master = master

        self.controllers = {}
        self.widgets = {} # holds all interactive widgets in self.view.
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
                  For example, "hot_plate" will key into the self.var_func_map
                  and self.setter_threads, so that the appropriate update
                  functions can be run.
            var_func_pairs - a list which maps variables to their respective
                             getter functions, for example the measured
                             temperature GUI element to the get_temperature()
                             function.
        """
        #Look through the command queue for this key and perform all queued commands.
        queue = self.command_queue_dict[key]
        for func, arg in queue:
            func(arg)
        del self.command_queue_dict[key]

        #Update all info/data labels in the GUI with most recent info.
        var_func_pairs = self.var_func_map[key]
        for var, func in var_func_pairs:
            var.set(func())


    def map_getters_to_vars(self) -> None:
        """
        Generate mapping between GUI elements that need to be updated over time
        and their respective getter functions.
        """
        self.var_func_map = {}
        hot_plate_pairs = []
        w = self.widgets["hot_plate"]
        c = self.hot_plate_controller
        hot_plate_pairs.append([w.serial_number_var, c.get_serial_number])
        hot_plate_pairs.append([w.plate_temp_var, c.get_plate_temperature])
        hot_plate_pairs.append([w.probe_temp_var, c.get_probe_temperature])
        hot_plate_pairs.append([w.target_temp_var, c.get_target_temperature])
        hot_plate_pairs.append([w.target_ramp_var, c.get_target_ramp])
        hot_plate_pairs.append([w.timer_var, c.get_timer])
        hot_plate_pairs.append([w.unit_var, c.get_temp_units])
        self.var_func_map["hot_plate"] = hot_plate_pairs

    def init_hot_plate(self) -> None:
        """
        Start the connection to the hot plate. If no hot plate is detected,
        use an emulated hot plate.
        """
        try:
            self.hot_plate_controller = HotPlateController()
        except Exception as e:
            print(e)
            print("Continuing using emulated hot plate controller.")
            self.hot_plate_controller = EmulatedHotPlateController()


    def init_motors(self) -> None:
        """
        Start the Zaber connection, and initialise the motor controller.
        If no stages are connected, initialise an emulated motor controller.
        """
        try:
            connection = Connection.open_serial_port("/dev/ttyACM0")
            self.controllers["motor"] = MotorController(connection)
        except ConnectionFailedException as e:
            print(e)
            print("Continuing using emulated motor controller.")
            self.controllers["motor"] = EmulatedMotorController(num_devices=1, num_axes=5)

    def init_gui(self) -> None:
        """
        Initialise the GUI view, where all the visuals will be handled.
        Sets self.widgets to the list of widgets in the GUIView.
        Also connect all buttons within the GUI to control functions.
        """
        self.view = GUIView(self.master,
                            num_motors=self.controllers["motor"].get_num_axes(),
                            units=motor_utils.length_units
                            )
        self.widgets = self.view.widgets

        #Take care of button mapping to function calls.
        #### Import location button
        self.widgets["save_btn"]["command"] = lambda w = self.widgets: save_values(w)
        self.widgets["load_btn"]["command"] = lambda w = self.widgets: load_values(w)

        #### Motor widgets
        for m_ctrl in self.widgets["motors"]:
            m_ctrl.pos_btn["command"] = lambda m=m_ctrl, w=self.widgets, c=self.controllers["motor"]: \
                                        motor_utils.motor_button_response(m, w, c, reverse=False, wait_until_idle=False)
            m_ctrl.neg_btn["command"] = lambda m = m_ctrl, w=self.widgets, c=self.controllers["motor"]: \
                                        motor_utils.motor_button_response(m, w, c, reverse=True)
            m_ctrl.move_abs_btn["command"] = lambda m = m_ctrl: self.move_absolute(m, wait_until_idle=False)
            m_ctrl.stop_btn["command"] = lambda m = m_ctrl: self.stop(m)
        self.widgets["move_abs_all_btn"]["command"] = lambda: self.move_absolute_all(wait_until_idle=False)
        self.widgets["motor_stop_all_btn"]["command"] = self.stop_all

        self.widgets["hot_plate"].set_target_temp_btn["command"] = self.set_target_temp
        self.widgets["hot_plate"].set_target_ramp_btn["command"] = self.set_target_ramp
        self.widgets["hot_plate"].set_timer_btn["command"] = self.set_timer
        self.widgets["hot_plate"].set_all_btn["command"] = self.set_all_hot_plate
        self.widgets["hot_plate"].stop_btn["command"] = self.stop_hot_plate
        self.widgets["hot_plate"].set_unit_btn["command"] = self.set_unit_hot_plate

    def set_unit_hot_plate(self) -> None:
        unit = self.widgets["hot_plate"].unit_option_menu.get()
        #Hot plate takes the "C" or "F" to change units.
        #Use the first letter of the chosen option
        print(unit[0])
        self.set_queue(key="hot_plate",
                       func=self.hot_plate_controller.set_temp_units,
                       arg=unit[0])

    def stop_hot_plate(self) -> None:
        self.set_timer(time="0")
        self.set_target_temp(temp="0")

    def set_heater_off(self) -> None:
        self.set_queue(key="hot_plate",
                       func=self.hot_plate_controller.set_heater_off,
                       arg=None)

    def set_all_hot_plate(self) -> None:
        self.set_target_temp()
        self.set_target_ramp()
        self.set_timer()

    def set_target_temp(self, temp=None) -> None:
        if temp is None:
            temp = self.widgets["hot_plate"].set_target_temp_ent.get()
        temp = temp.zfill(3) #hot plate takes max 3 digit temp
        self.set_queue(key="hot_plate",
                       func=self.hot_plate_controller.set_target_temperature,
                       arg=temp)

    def set_target_ramp(self) -> None:
        ramp = self.widgets["hot_plate"].set_target_ramp_ent.get()
        ramp = ramp.zfill(3)
        self.set_queue(key="hot_plate",
                       func=self.hot_plate_controller.set_target_ramp,
                       arg=ramp)

    def set_timer(self, time=None) -> None:
        if time is None:
            time = self.widgets["hot_plate"].set_timer_ent.get()
        time = time.zfill(6)
        if int(time[-2:]) <= 59:
            self.set_queue(key="hot_plate",
                           func=self.hot_plate_controller.set_timer,
                           arg=time)
        else:
            print("Time must be in format HHMMSS, SS < 60.")

    def stop_all(self) -> None:
        """
        Stop all axes.
        Could also use device.all_axes.stop(), but if we have multiple devices
        we'd have to iterate over all devices.
        Each axis is already assigned to a control widget, just iterate over that.
        """
        for m_ctrl in self.widgets["motors"]():
            self.stop(m_ctrl)

    def stop(self, m) -> None:
        """
        Stop a specific axis, selected by the motor widget.

        Parameters:
            m - The motor widget associated with the stage to stop.
        """
        self.controllers["motor"].stop(m.id)

    def move_absolute_all(self, wait_until_idle=False) -> None:
        """
        Move all axes to the locations set on the tk.Entry's.

        Parameters:
            wait_until_idle - Whether to have blocking movement.
        """
        for m_ctrl in self.widgets["motors"]():
            self.move_absolute(m_ctrl, wait_until_idle=wait_until_idle)

    def move_absolute(self, m, wait_until_idle=False) -> None:
        """
        Move a specific axes to a location set by the motor widget's
        tk.Entry().

        Parameters:
            m - MotorControlWidget associated with the axis to move.
            wait_until_idle - Whether to have blocking movement.
        """
        # Get location to move to.
        loc = float(m.move_abs_ent.get())
        units = motor_utils.get_selected_length_unit(self.widgets)
        self.controllers["motor"].move_absolute(
                                m.id,
                                loc,
                                units,
                                wait_until_idle=wait_until_idle
                                )

    # def get_serial_ports(self):
    #     """ Lists serial port names
    #
    #         :raises EnvironmentError:
    #             On unsupported or unknown platforms
    #         :returns:
    #             A list of the serial ports available on the system
    #     """
    #     if sys.platform.startswith('win'):
    #         ports = ['COM%s' % (i + 1) for i in range(256)]
    #     elif sys.platform.startswith('linux') or sys.platform.startswith('cygwin'):
    #         # this excludes your current terminal "/dev/tty"
    #         ports = glob.glob('/dev/tty[A-Za-z]*')
    #     elif sys.platform.startswith('darwin'):
    #         ports = glob.glob('/dev/tty.*')
    #     else:
    #         raise EnvironmentError('Unsupported platform')
    #
    #     result = []
    #     for port in ports:
    #         try:
    #             s = serial.Serial(port)
    #             s.close()
    #             result.append(port)
    #         except (OSError, serial.SerialException):
    #             pass
    #     return result
