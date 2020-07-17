import tkinter as tk
from zaber_motion import Units
from .widgets import OptionMenuWidget, MotorControlWidget

class GUIView():
    def __init__(self, master=None, num_motors=0, units={}):
        self.master = master
        self.units = units
        self.set_title()
        self.create_side_widgets()
        self.create_motor_widgets(num_motors)
        self.set_grid_weights()


    def create_side_widgets(self):
        side_frame = tk.Frame(self.master)
        self.save_loc_btn = tk.Button(side_frame, text="Save As")
        self.load_loc_btn = tk.Button(side_frame, text="Load")
        self.unit_option_menu = OptionMenuWidget(side_frame, list(self.units.keys()))
        self.save_loc_btn.grid(row=0, column=0)
        self.load_loc_btn.grid(row=1, column=0)
        self.unit_option_menu.grid(row=2, column=0)
        side_frame.grid(row=1, column=0)

    def create_motor_widgets(self, num_motors):
        motor_frame = tk.Frame(self.master)
        motor_frame.grid(row=1, column=1, sticky="NESW")

        self.motor_control_widgets = []
        for i in range(num_motors):
            m_ctrl = MotorControlWidget(motor_frame, id=i)
            m_ctrl.grid(row=0, column=1+i, sticky="NESW")
            self.motor_control_widgets.append(m_ctrl)

    def set_title(self):
        title_frame = tk.Frame(self.master)
        title = tk.Label(title_frame, text="Boreas v0.1", justify="center")
        title.grid(row=0, column=0, sticky="NESW")
        title_frame.grid(row=0, column=0, sticky="NESW")

    def set_grid_weights(self):
        # Set grid cell weighting
        num_rows, num_cols = self.master.grid_size()
        for r in range(num_rows):
            self.master.grid_rowconfigure(r, weight=1)
        for c in range(num_cols):
            self.master.grid_columnconfigure(c, weight=1)
