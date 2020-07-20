import tkinter as tk
from tkinter import filedialog
from .gui_view import GUIView
from .motor_controller import MotorController
from .emulated_motor_controller import EmulatedMotorController
from zaber_motion import Units
from zaber_motion.ascii import Connection
from zaber_motion.exceptions.connection_failed_exception import ConnectionFailedException
import json

class GUIController():
    # This class will be the brains behind the GUI. It should take care of logic
    # as well as send signals in response to GUI actions, but it should not be
    # directly responsible for actuation.
    def __init__(self, master):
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
        self.update()
        self.init_zaber()
        self.init_gui()

    def update(self):
        # Place processes that need to be constantly updated in here.
        self.master.after(1000, self.update)

    def init_zaber(self):
        try:
            connection = Connection.open_serial_port("/dev/ttyACM0")
            self.motor_controller = MotorController(connection)
        except ConnectionFailedException as e:
            print(e)
            print("Continuing using emulated motor controller.")
            self.motor_controller = EmulatedMotorController(num_devices=1, num_axes=5)

    def init_gui(self):
        self.view = GUIView(self.master,
                            num_motors=self.motor_controller.get_num_axes(),
                            units=self.length_units
                            )

        #Take care of button mapping to function calls.
        #### Import location button
        self.view.load_loc_btn["command"] = self.import_saved_values
        self.view.save_loc_btn["command"] = self.save_values

        #### Motor widgets
        for m_ctrl in self.view.motor_control_widgets:
            m_ctrl.pos_btn["command"] = lambda m = m_ctrl: self.move_motor(m, forward=True, wait_until_idle=False)
            m_ctrl.neg_btn["command"] = lambda m = m_ctrl: self.move_motor(m, forward=False)
            m_ctrl.move_abs_btn["command"] = lambda m = m_ctrl: self.move_absolute(m, wait_until_idle=False)
            m_ctrl.stop_btn["command"] = lambda m = m_ctrl: self.stop(m)
        self.view.go_all_button["command"] = lambda: self.move_absolute_all(wait_until_idle=False)
        self.view.stop_all_button["command"] = self.stop_all
        #Start the GUI mainloop.
        self.master.mainloop()

    def stop_all(self):
        #Could also use device.all_axes.stop(), but if we have multiple devices
        #we'd have to iterate over all devices.
        #Each axis is already assigned to a control widget, just iterate over that.
        for m_ctrl in self.view.motor_control_widgets:
            self.stop(m_ctrl)

    def stop(self, m):
        self.motor_controller.stop(m.id)

    def move_absolute_all(self, wait_until_idle=False):
        for m_ctrl in self.view.motor_control_widgets:
            self.move_absolute(m_ctrl, wait_until_idle=wait_until_idle)

    def move_absolute(self, m, wait_until_idle=False):
        # Get location to move to.
        loc = m.move_abs_ent.get()
        units = self.get_selected_length_unit()
        self.motor_controller.move_absolute(
                                m.id,
                                loc,
                                units,
                                wait_until_idle=wait_until_idle
                                )

    def save_values(self):
        print("Save locations")
        save_file_name = filedialog.asksaveasfilename(
                    defaultextension=".json",
                    filetypes=(("JSON file", "*.json"),("All Files", "*.*"))
                    )
        if save_file_name:
            motor_inc_vals = {}
            move_abs_vals = {}
            for m_ctrl in self.view.motor_control_widgets:
                motor_inc_vals[m_ctrl.id] = m_ctrl.inc_ent.get()
                move_abs_vals[m_ctrl.id] = m_ctrl.move_abs_ent.get()
            # unit_option_val = {"unit_option_val": self.view.unit_option_menu.get()}
            all_data = {"motor_inc_vals": motor_inc_vals,
                        "move_abs_vals": move_abs_vals,
                        "unit_option_val": self.view.unit_option_menu.get()
                       }
            with open(save_file_name, 'w') as f:
                json.dump(all_data, f)

    def import_saved_values(self):
        print("Import saved locations")
        file_path = filedialog.askopenfilename()
        if file_path:
            with open(file_path) as f:
                loaded_data = json.load(f)
        motor_inc_vals = loaded_data["motor_inc_vals"]
        for id, loc in motor_inc_vals.items():
            entry = self.view.motor_control_widgets[int(id)].inc_ent
            entry.delete(0, tk.END)
            entry.insert(tk.END, float(loc))
        move_abs_vals = loaded_data["move_abs_vals"]
        for id, loc in move_abs_vals.items():
            entry = self.view.motor_control_widgets[int(id)].move_abs_ent
            entry.delete(0, tk.END)
            entry.insert(tk.END, float(loc))
        unit_option_val = loaded_data["unit_option_val"]
        self.view.unit_option_menu.set_val(unit_option_val)




    # Returns the currently selected length unit in zaber unit form.
    def get_selected_length_unit(self):
        unit_str = self.view.unit_option_menu.get()
        length_unit = self.length_units[unit_str]
        return length_unit

    # Returns the currently selected length unit in zaber unit form.
    def get_selected_velocity_unit(self):
        unit_str = self.view.unit_option_menu.get()
        vel_unit = self.velocity_units[unit_str]
        return vel_unit

    #Takes in a motor control widget ID, and tells MotorController which
    #motor to actuate, and with what parameters.
    #The entire control widget is needed so that we know how fast to go,
    #how far to move, and whether to jog or move once.
    def move_motor(self, m, forward=True, wait_until_idle=False):
        #First, get numeric parameter.
        try:
            entry_val = float(m.inc_ent.get())
        except ValueError:
            print("Please enter a float/int.")
            return

        #Determine direction.
        if not forward:
            entry_val = -entry_val

        #Determine whether to jog or to increment.
        if m.is_jogging():
            self.motor_controller.jog(
                        m.id,
                        entry_val,
                        units=self.get_selected_velocity_unit()
                        )
        else:
            self.motor_controller.move_relative(
                        m.id,
                        entry_val,
                        units=self.get_selected_length_unit(),
                        wait_until_idle=wait_until_idle
                        )
