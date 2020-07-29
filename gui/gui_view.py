import tkinter as tk
from zaber_motion import Units
from .widgets import OptionMenuWidget, MotorControlWidget, \
                     MotorSpeedWidget, HotPlateControlWidget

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

        # self.pages = []
        self.pages = {}
        self.create_and_add_page(text="Motion")
        self.create_and_add_page(text="Speed")
        self.create_and_add_page(text="Hot plate")

        self.create_side_widgets()
        self.create_motor_widgets(num_motors)
        self.create_speed_config(num_motors)
        self.create_hot_plate_page()

        for page in self.pages.values():
            self.set_grid_weights(page)


    def create_and_add_page(self, text=""):
        """
        Creates a page on the tabbed notebook framework, and sets a text field.
        Assumes that this page's parent is a tk.Notebook.
        """
        new_page = tk.Frame(self.master)
        self.pages[text] = new_page
        # self.pages.append(new_page)
        self.master.add(new_page, text=text)

    def create_hot_plate_page(self):
        """
        Create and place the hot plate widget on the hot plate page tab.
        """
        hot_plate_frame = tk.Frame(self.pages["Hot plate"])
        hot_plate_frame.grid(row=0, column=0)

        self.hot_plate_control_widget = HotPlateControlWidget(hot_plate_frame)
        self.hot_plate_control_widget.grid(row=0, column=0)

        self.set_grid_weights(self.hot_plate_control_widget)
        self.set_grid_weights(hot_plate_frame)

    def create_speed_config(self, num_motors):
        """
        Create the speed configuration widgets, on the speed page of the GUI.
        """
        speed_frame = tk.Frame(self.pages["Speed"])
        speed_frame.grid(row=0, column=0)

        label_frame = tk.Frame(speed_frame)
        label = tk.Label(label_frame,
                         text="Currently selected length scale:"
                         )
        unit_label = tk.Label(label_frame,
                              textvariable=self.unit_option_menu.var
                              )
        label.grid(row=0, column=0)
        unit_label.grid(row=0, column=1)
        label_frame.grid(row=0, column=0)

        speed_configs_frame = tk.Frame(speed_frame)
        self.motor_speed_configs = []
        for id in range(num_motors):
            m_speed = MotorSpeedWidget(speed_configs_frame, id)
            m_speed.grid(row=id, column=0)
            self.motor_speed_configs.append(m_speed)
        speed_configs_frame.grid(row=1, column=0)


    def create_side_widgets(self) -> None:
        """
        Create the widgets on the left side of the GUI.
        """
        page = self.pages["Motion"]
        side_frame = tk.Frame(page)
        self.save_loc_btn = tk.Button(side_frame, text="Save As", takefocus=0)
        self.load_loc_btn = tk.Button(side_frame, text="Load", takefocus=0)
        self.unit_option_menu = OptionMenuWidget(
                                side_frame,
                                list(self.units.keys())
                                )
        self.save_loc_btn.grid(row=0, column=0)
        self.load_loc_btn.grid(row=1, column=0)
        self.unit_option_menu.grid(row=2, column=0)
        side_frame.grid(row=0, column=0)

    def create_motor_widgets(self, num_motors) -> None:
        """
        Create the motor control widgets, and the global "Go", "Stop" buttons.

        Parameters:
            num_motors: the number of control widgets to instantiate.
        """
        motor_frame = tk.Frame(self.pages["Motion"])
        motor_frame.grid(row=0, column=1, sticky="NESW")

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

    def set_grid_weights(self, frame) -> None:
        """ Set the grid cell weighting, so GUI looks aesthetically balanced. """
        num_cols, num_rows = frame.grid_size()
        for r in range(num_rows):
            frame.grid_rowconfigure(r, weight=1)
        for c in range(num_cols):
            frame.grid_columnconfigure(c, weight=1)
