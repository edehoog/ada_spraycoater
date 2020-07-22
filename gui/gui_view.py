import tkinter as tk
from zaber_motion import Units
from .widgets import OptionMenuWidget, MotorControlWidget

class GUIView():
    """
    Class that handles all of the visuals and grid placements of widgets
    for the GUI.
    """
    def __init__(self, master=None, num_motors=0, units={}) -> None:
        """
        Initialise the GUI, and make sure that the widgets are spaced and
        laid out properly.

        Parameters:
            master - Parent widget.
            units - dictionary of units to populate units OptionMenu.
        """
        self.master = master
        self.units = units
        self.page1 = tk.Frame(self.master)
        self.set_title()
        self.create_side_widgets()
        self.create_motor_widgets(num_motors)
        self.set_grid_weights(self.page1)
        self.master.add(self.page1, text="Page1")


    def create_side_widgets(self) -> None:
        """
        Create the widgets on the left side of the GUI.
        """
        side_frame = tk.Frame(self.page1)
        self.save_loc_btn = tk.Button(side_frame, text="Save As", takefocus=0)
        self.load_loc_btn = tk.Button(side_frame, text="Load", takefocus=0)
        self.unit_option_menu = OptionMenuWidget(
                                side_frame,
                                list(self.units.keys())
                                )
        self.save_loc_btn.grid(row=0, column=0)
        self.load_loc_btn.grid(row=1, column=0)
        self.unit_option_menu.grid(row=2, column=0)
        side_frame.grid(row=1, column=0)

    def create_motor_widgets(self, num_motors) -> None:
        """
        Create the motor control widgets, and the global "Go", "Stop" buttons.

        Parameters:
            num_motors: the number of control widgets to instantiate.
        """
        motor_frame = tk.Frame(self.page1)
        motor_frame.grid(row=1, column=1, sticky="NESW")

        self.motor_control_widgets = []
        for i in range(num_motors):
            m_ctrl = MotorControlWidget(motor_frame, id=i)
            m_ctrl.grid(row=0, column=1+i, sticky="NESW")
            self.motor_control_widgets.append(m_ctrl)
        global_button_frame = tk.Frame(motor_frame)
        global_button_frame.grid(row=1,
                                 column=0,
                                 columnspan=motor_frame.grid_size()[0],
                                 sticky="NESW",
                                 pady=5
                                 )
        self.go_all_button = tk.Button(global_button_frame,
                                       text="Go all",
                                       takefocus=0)
        self.stop_all_button = tk.Button(global_button_frame,
                                         text="STOP ALL",
                                         fg="red",
                                         takefocus=0
                                         )
        self.go_all_button.grid(row=0, column=0, sticky="NESW")
        self.stop_all_button.grid(row=0, column=1, sticky="NESW")
        self.set_grid_weights(global_button_frame)

    def set_title(self) -> None:
        """ Place a label onto the upper left side of the GUI """
        title_frame = tk.Frame(self.page1)
        title = tk.Label(title_frame, text="Boreas v0.1", justify="center")
        title.grid(row=0, column=0, sticky="NESW")
        title_frame.grid(row=0, column=0, sticky="NESW")

    def set_grid_weights(self, frame) -> None:
        """ Set the grid cell weighting, so GUI looks aesthetically balanced. """
        num_cols, num_rows = frame.grid_size()
        for r in range(num_rows):
            frame.grid_rowconfigure(r, weight=1)
        for c in range(num_cols):
            frame.grid_columnconfigure(c, weight=1)
