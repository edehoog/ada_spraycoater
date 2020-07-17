import tkinter as tk
from .motor_control_widget import MotorControlWidget

class GUIView():
    def __init__(self, master=None, num_motors=0):
        self.master = master
        # self.master.geometry('1000x500')

        self.title_frame = tk.Frame(master)
        self.title = tk.Label(self.title_frame, text="Boreas v0.1", justify="center")
        self.title.grid(row=0, column=0, sticky='NESW')
        self.title_frame.grid(row=0, column=0, sticky='NESW')

        #place all motor widgets into a single frame.
        self.motor_frame = tk.Frame(master)
        self.motor_frame.grid(row=1, column=1, sticky='NESW')
        self.motor_control_widgets = []

        #TODO: fix this to detect if motor_controller has found any,
        # or even check if a connection is made to the stages.
        if num_motors == 0:
            num_motors = 5
        for i in range(num_motors):
            # m_ctrl = MotorControlWidget(self, id=i)
            m_ctrl = MotorControlWidget(self.motor_frame, id=i)
            m_ctrl.grid(row=0, column=i, sticky='NESW')
            self.motor_control_widgets.append(m_ctrl)

        num_rows, num_cols = self.master.grid_size()
        for r in range(num_rows):
            self.master.grid_rowconfigure(r, weight=1)
        for c in range(num_cols):
            self.master.grid_columnconfigure(c, weight=1)
