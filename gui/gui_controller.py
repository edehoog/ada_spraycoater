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
                            units=self.length_units)

        #Take care of button mapping to function calls.
        #### Import location button
        self.view.load_loc_btn["command"] = self.import_saved_locations
        self.view.save_loc_btn["command"] = self.save_locations

        #### Motor widgets
        for m_ctrl in self.view.motor_control_widgets:
            m_ctrl.pos_btn["command"] = lambda m = m_ctrl: self.move_motor(m, forward=True)
            m_ctrl.neg_btn["command"] = lambda m = m_ctrl: self.move_motor(m, forward=False)

        #Start the GUI mainloop.
        self.master.mainloop()

    def save_locations(self):
        print("Save locations")
        save_file_name = filedialog.asksaveasfilename(
                    defaultextension=".json",
                    filetypes=(("JSON file", "*.json"),("All Files", "*.*"))
                    )
        if save_file_name:
            data = {}
            for mc in self.view.motor_control_widgets:
                data[mc.id] = mc.inc_ent.get()
            with open(save_file_name, 'w') as f:
                json.dump(data, f)

    def import_saved_locations(self):
        print("Import saved locations")
        file_path = filedialog.askopenfilename()
        if file_path:
            with open(file_path) as f:
                loaded_data = json.load(f)
        for id, loc in loaded_data.items():
            entry = self.view.motor_control_widgets[int(id)].inc_ent
            entry.delete(0, tk.END)
            entry.insert(tk.END, float(loc))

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
    def move_motor(self, m, forward=True):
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
            self.motor_controller.jog(m.id, entry_val, units=self.get_selected_velocity_unit())
        else:
            self.motor_controller.move(m.id, entry_val, units=self.get_selected_length_unit())
