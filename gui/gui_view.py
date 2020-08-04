import tkinter as tk
# from zaber_motion import Units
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

        self.pages = {} # dictionary to hold all the pages, keyed by tab text.
        self.widgets = {} # dictionary of interactive widgets

        self.create_motion_page(num_motors)
        self.create_speed_config_page(num_motors)
        self.create_hot_plate_page()

        for page in self.pages.values():
            self.set_grid_weights(page)

    def set_axis_names(self, names):
        for id, axis in enumerate(self.widgets["motors"]):
            axis.id_label["text"] = str(id+1)+":"+names[id]

    def create_motion_page(self, num_motors):
        self.create_and_add_page(text="Motion")
        self.create_side_widgets()
        self.create_motor_widgets(num_motors)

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
        self.create_and_add_page(text="Hot plate")
        hot_plate_frame = tk.Frame(self.pages["Hot plate"])
        hot_plate_frame.grid(row=0, column=0)

        hot_plate_control_widget = HotPlateControlWidget(hot_plate_frame)
        hot_plate_control_widget.grid(row=0, column=0)
        self.widgets["hot_plate"] = hot_plate_control_widget

        self.set_grid_weights(hot_plate_control_widget)
        self.set_grid_weights(hot_plate_frame)

    def create_speed_config_page(self, num_motors):
        """
        Create the speed configuration widgets, on the speed page of the GUI.
        """
        self.create_and_add_page(text="Speed")

        speed_frame = tk.Frame(self.pages["Speed"])
        speed_frame.grid(row=0, column=0)

        label_frame = tk.Frame(speed_frame)
        label = tk.Label(label_frame,
                         text="Currently selected length scale:"
                         )
        unit_label = tk.Label(label_frame,
                              textvariable=self.widgets["length_unit_opt_menu"].var
                              )
        label.grid(row=0, column=0)
        unit_label.grid(row=0, column=1)
        label_frame.grid(row=0, column=0)

        speed_configs_frame = tk.Frame(speed_frame)
        motor_speed_widgets = []
        for id in range(num_motors):
            m_speed = MotorSpeedWidget(speed_configs_frame, id)
            m_speed.grid(row=id, column=0)
            motor_speed_widgets.append(m_speed)
        self.widgets["motor_speeds"] = motor_speed_widgets
        speed_configs_frame.grid(row=1, column=0)


    def create_side_widgets(self) -> None:
        """
        Create the widgets on the left side of the GUI.
        """
        page = self.pages["Motion"]
        side_frame = tk.Frame(page)
        self.widgets["save_btn"] = tk.Button(side_frame, text="Save As", takefocus=0)
        self.widgets["load_btn"] = tk.Button(side_frame, text="Load", takefocus=0)
        self.widgets["length_unit_opt_menu"] = OptionMenuWidget(
                                side_frame,
                                list(self.units.keys())
                                )
        self.widgets["save_btn"].grid(row=0, column=0)
        self.widgets["load_btn"].grid(row=1, column=0)
        self.widgets["length_unit_opt_menu"].grid(row=2, column=0)
        side_frame.grid(row=0, column=0)

    def create_motor_widgets(self, num_motors) -> None:
        """
        Create the motor control widgets, and the global "Go", "Stop" buttons.

        Parameters:
            num_motors: the number of control widgets to instantiate.
        """
        motor_frame = tk.Frame(self.pages["Motion"])
        motor_frame.grid(row=0, column=1, sticky="NESW")

        motor_widgets = []
        for i in range(num_motors):
            m_ctrl = MotorControlWidget(motor_frame, id=i)
            m_ctrl.grid(row=0, column=1+i, sticky="NESW")
            motor_widgets.append(m_ctrl)
        self.widgets["motors"] = motor_widgets
        global_button_frame = tk.Frame(motor_frame)
        global_button_frame.grid(row=1,
                                 column=0,
                                 columnspan=motor_frame.grid_size()[0],
                                 sticky="NESW",
                                 pady=5
                                 )
        self.widgets["move_abs_all_btn"] = tk.Button(global_button_frame,
                                       text="Go all",
                                       takefocus=0)
        self.widgets["motor_stop_all_btn"] = tk.Button(global_button_frame,
                                         text="STOP ALL",
                                         fg="red",
                                         takefocus=0
                                         )
        self.widgets["move_abs_all_btn"].grid(row=0, column=0, sticky="NESW")
        self.widgets["motor_stop_all_btn"].grid(row=0, column=1, sticky="NESW")
        self.set_grid_weights(global_button_frame)

    def get_zaber_unit(self):
        unit_str = self.widgets["length_unit_opt_menu"].get()
        return self.units[unit_str]

    def set_grid_weights(self, frame) -> None:
        """ Set the grid cell weighting, so GUI looks aesthetically balanced. """
        num_cols, num_rows = frame.grid_size()
        for r in range(num_rows):
            frame.grid_rowconfigure(r, weight=1)
        for c in range(num_cols):
            frame.grid_columnconfigure(c, weight=1)

    def display_motor_positions(self, positions):
        for i, pos in enumerate(positions):
            # float_pos = float(pos)
            formatted_num = "{:06.3f}".format(float(pos))
            self.widgets["motors"][i].pos_var.set(formatted_num)
