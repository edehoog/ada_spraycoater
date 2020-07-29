#Python package imports
import tkinter as tk
from tkinter import filedialog
import json
import serial
import threading

#Zaber imports
from zaber_motion import Units
from zaber_motion.ascii import Connection
from zaber_motion.exceptions.connection_failed_exception import ConnectionFailedException

#Local imports
from .gui_view import GUIView
from motor_controller.motor_controller import MotorController
from motor_controller.emulated_motor_controller import EmulatedMotorController
from hot_plate_controller.hot_plate_controller import HotPlateController
from hot_plate_controller.emulated_hot_plate_controller import EmulatedHotPlateController

from collections import defaultdict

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
        self.length_units = {"nm" : Units.LENGTH_NANOMETRES,
                             "um" : Units.LENGTH_MICROMETRES,
                             "mm" : Units.LENGTH_MILLIMETRES,
                             "cm" : Units.LENGTH_CENTIMETRES,
                             "m" : Units.LENGTH_METRES,
                             "in (sacrilegious)" : Units.LENGTH_INCHES,
                             }
        self.velocity_units = {"nm" : Units.VELOCITY_NANOMETRES_PER_SECOND,
                             "um" : Units.VELOCITY_MICROMETRES_PER_SECOND,
                             "mm" : Units.VELOCITY_MILLIMETRES_PER_SECOND,
                             "cm" : Units.VELOCITY_CENTIMETRES_PER_SECOND,
                             "m" : Units.VELOCITY_METRES_PER_SECOND,
                             "in (sacrilegious)" : Units.VELOCITY_INCHES_PER_SECOND,
                             }

        self.info_threads = {}
        self.command_queue_dict = defaultdict(list)
        self.init_zaber()
        self.init_hot_plate()
        self.init_gui()
        self.map_update_vars()
        self.create_info_threads()
        self.update()

        self.master.mainloop()

    def update(self) -> None:
        """
        Place processes that need to be constantly updated in here.
        """
        self.update_info_threads()
        # self.update_set_threads()
        self.master.after(1000, self.update)

    # def update_set_threads(self):
    #     delete_keys = []
    #     for key, thread in self.setter_threads.items():
    #         if thread.ident is None:
    #             thread.start()
    #         elif not thread.is_alive():
    #             delete_keys.append(key)
    #     for key in delete_keys:
    #         del self.setter_threads[key]
    #     pass

    def update_info_threads(self):
        """
        Run through the dictionary of lists, and start all update threads that
        get info if they are not currently running.
        Threads can only be run one time, so a new, identical thread
        needs to be created.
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
        self.command_queue_dict[key].append([func, arg])

    def create_info_threads(self):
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

        #First, update all info/data labels in the GUI with most recent info.
        var_func_pairs = self.var_func_map[key]
        for var, func in var_func_pairs:
            var.set(func())

        #Now, look through the command queue for this key and perform all queued commands.
        queue = self.command_queue_dict[key]
        for func, arg in queue:
            func(arg)
        del self.command_queue_dict[key]

    def map_update_vars(self) -> None:
        self.var_func_map = {}
        hot_plate_pairs = []
        w = self.view.hot_plate_control_widget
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


    def init_zaber(self) -> None:
        """
        Start the Zaber connection, and initialise the motor controller.
        If no stages are connected, initialise an emulated motor controller.
        """
        try:
            connection = Connection.open_serial_port("/dev/ttyACM0")
            self.motor_controller = MotorController(connection)
        except ConnectionFailedException as e:
            print(e)
            print("Continuing using emulated motor controller.")
            self.motor_controller = EmulatedMotorController(num_devices=1, num_axes=5)

    def init_gui(self) -> None:
        """
        Initialise the GUI view, where all the visuals will be handled.
        Also connect all buttons within the GUI to control functions.
        """
        self.view = GUIView(self.master,
                            num_motors=self.motor_controller.get_num_axes(),
                            units=self.length_units
                            )

        #Take care of button mapping to function calls.
        #### Import location button
        self.view.load_loc_btn["command"] = self.import_saved_values
        self.view.save_loc_btn["command"] = self.save_values

        #### Motor widgets
        for m_ctrl in self.get_motor_controls():
            m_ctrl.pos_btn["command"] = lambda m = m_ctrl: self.motor_button_response(m, reverse=False, wait_until_idle=False)
            m_ctrl.neg_btn["command"] = lambda m = m_ctrl: self.motor_button_response(m, reverse=True)
            m_ctrl.move_abs_btn["command"] = lambda m = m_ctrl: self.move_absolute(m, wait_until_idle=False)
            m_ctrl.stop_btn["command"] = lambda m = m_ctrl: self.stop(m)
        self.view.go_all_button["command"] = lambda: self.move_absolute_all(wait_until_idle=False)
        self.view.stop_all_button["command"] = self.stop_all

        self.view.hot_plate_control_widget.set_target_temp_btn["command"] = self.set_target_temp
        self.view.hot_plate_control_widget.set_target_ramp_btn["command"] = self.set_target_ramp
        self.view.hot_plate_control_widget.set_timer_btn["command"] = self.set_timer
        self.view.hot_plate_control_widget.set_all_btn["command"] = self.set_all_hot_plate
        self.view.hot_plate_control_widget.stop_btn["command"] = self.stop_hot_plate
        self.view.hot_plate_control_widget.set_unit_btn["command"] = self.set_unit_hot_plate

    def set_unit_hot_plate(self) -> None:
        unit = self.view.hot_plate_control_widget.unit_option_menu.get()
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
            temp = self.view.hot_plate_control_widget.set_target_temp_ent.get()
        temp = temp.zfill(3) #hot plate takes max 3 digit temp
        self.set_queue(key="hot_plate",
                       func=self.hot_plate_controller.set_target_temperature,
                       arg=temp)

    def set_target_ramp(self) -> None:
        ramp = self.view.hot_plate_control_widget.set_target_ramp_ent.get()
        ramp = ramp.zfill(3)
        self.set_queue(key="hot_plate",
                       func=self.hot_plate_controller.set_target_ramp,
                       arg=ramp)

    def set_timer(self, time=None) -> None:
        if time is None:
            time = self.view.hot_plate_control_widget.set_timer_ent.get()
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
        for m_ctrl in self.get_motor_controls():
            self.stop(m_ctrl)

    def stop(self, m) -> None:
        """
        Stop a specific axis, selected by the motor widget.

        Parameters:
            m - The motor widget associated with the stage to stop.
        """
        self.motor_controller.stop(m.id)

    def move_absolute_all(self, wait_until_idle=False) -> None:
        """
        Move all axes to the locations set on the tk.Entry's.

        Parameters:
            wait_until_idle - Whether to have blocking movement.
        """
        for m_ctrl in self.get_motor_controls():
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
        units = self.get_selected_length_unit()
        self.motor_controller.move_absolute(
                                m.id,
                                loc,
                                units,
                                wait_until_idle=wait_until_idle
                                )

    def save_values(self) -> None:
        """ Open a dialog and save the current configuration to a JSON file. """
        print("Save locations")
        save_file_name = filedialog.asksaveasfilename(
                    defaultextension=".json",
                    filetypes=(("JSON file", "*.json"),("All Files", "*.*"))
                    )
        if save_file_name:
            motor_inc_vals = {}
            move_abs_vals = {}
            for m_ctrl in self.get_motor_controls():
                motor_inc_vals[m_ctrl.id] = m_ctrl.inc_ent.get()
                move_abs_vals[m_ctrl.id] = m_ctrl.move_abs_ent.get()
            speed_vals = {}
            for id, speed_widget in enumerate(self.get_motor_speeds()):
                speed_vals[id] = speed_widget.get()
            unit_option_val = self.view.unit_option_menu.get()
            all_data = {"motor_inc_vals": motor_inc_vals,
                        "move_abs_vals": move_abs_vals,
                        "unit_option_val": unit_option_val,
                        "speed_vals": speed_vals
                       }
            with open(save_file_name, 'w') as f:
                json.dump(all_data, f, indent=4)

    def import_saved_values(self) -> None:
        """ Load saved values from a JSON into the current configuration. """
        print("Import saved locations")
        file_path = filedialog.askopenfilename()
        if file_path:
            with open(file_path) as f:
                loaded_data = json.load(f)
                motor_inc_vals = loaded_data["motor_inc_vals"]
                for id, val in motor_inc_vals.items():
                    entry = self.get_motor_controls()[int(id)].inc_ent
                    entry.insert(tk.END, float(val))
                move_abs_vals = loaded_data["move_abs_vals"]
                for id, loc in move_abs_vals.items():
                    entry = self.get_motor_controls()[int(id)].move_abs_ent
                    entry.insert(tk.END, float(loc))
                unit_option_val = loaded_data["unit_option_val"]
                self.view.unit_option_menu.set_val(unit_option_val)
                speed_vals = loaded_data["speed_vals"]
                for id, speed in speed_vals.items():
                    speed_config = self.get_motor_speeds()[int(id)].set(float(speed))

    def get_motor_controls(self):
        return self.view.motor_control_widgets

    def get_motor_speeds(self):
        return self.view.motor_speed_configs


    def get_selected_length_unit(self) -> Units:
        """ Returns the currently selected length unit in zaber unit form. """
        unit_str = self.view.unit_option_menu.get()
        length_unit = self.length_units[unit_str]
        return length_unit

    def get_selected_velocity_unit(self) -> Units:
        """ Returns the currently selected length unit in zaber unit form. """
        unit_str = self.view.unit_option_menu.get()
        vel_unit = self.velocity_units[unit_str]
        return vel_unit

    def motor_button_response(self,
                              m,
                              reverse=False,
                              wait_until_idle=False) -> None:
        """
        Takes in a motor control widget ID, and tells MotorController which
        motor to actuate, and with what parameters.
        The entire control widget is needed so that we know how fast to go,
        how far to move, and whether to jog or move once.

        Parameters:
            m - MotorControlWidget associated with the axis to move.
            reverse - Provides the direction to actuate the stage.
            wait_until_idle - Whether to use blocking or nonblocking movement.
        """
        if m.is_jogging():
            self.move_jog(m, reverse=reverse, wait_until_idle=wait_until_idle)
        else:
            self.move_relative(m, reverse=reverse, wait_until_idle=wait_until_idle)

    def move_jog(self, m, reverse=False, wait_until_idle=False):
        """
        Jog an axis, using speeds from the speed config page.
        """
        try:
            speed = float(self.get_motor_speeds()[m.id].get())
            # Encode direction into speed as well.
            # Multiply by 1 if reverse = True, -1 otherwise.
            speed *= (-1)**int(reverse)
        except ValueError:
            print("Please enter a float/int for speed.")
            return
        self.motor_controller.jog(
                    m.id,
                    speed,
                    units=self.get_selected_velocity_unit()
                    )

    def move_relative(self, m, reverse=False, wait_until_idle=False) -> None:
        """
        Move an axis a relative distance from where it currently is.
        """
        try:
            distance = float(m.inc_ent.get())
            # Encode direction into distance as well.
            # Multiply by 1 if reverse = True, -1 otherwise.
            distance *= (-1)**int(reverse)
        except ValueError:
            print("Please enter a float/int for distance.")
            return

        self.motor_controller.move_relative(
                    m.id,
                    distance,
                    units=self.get_selected_length_unit(),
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
