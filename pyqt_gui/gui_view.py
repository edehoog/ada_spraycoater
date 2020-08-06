import tkinter as tk
# from zaber_motion import Units
from .widgets import OptionMenuWidget, MotorControlWidget, \
                     MotorSpeedWidget, HotPlateControlWidget

from .widgets import MainWidget
from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from PyQt5 import QtCore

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

        # self.pages = {} # dictionary to hold all the pages, keyed by tab text.
        self.widgets = {} # dictionary of interactive widgets

        main_widget = MainWidget(master)
        master.setCentralWidget(main_widget)
        self.widgets["main_widget"] = main_widget

        self.create_motion_page(num_motors)
        self.create_speed_config_page(num_motors)
        self.create_hot_plate_page()

        master.adjustSize()

    def set_axis_names(self, names):
        for id, axis in enumerate(self.widgets["motors"]):
            axis.id_label.setText(str(id+1)+": "+names[id])

    def create_motion_page(self, num_motors):
        # self.create_and_add_page(text="Motion")
        motor_page = self.widgets["main_widget"].add_tab("Motors")
        self.widgets["motor_page"] = motor_page
        motor_page.layout = QHBoxLayout(motor_page)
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
        hot_plate_page = self.widgets["main_widget"].add_tab("Hot plate")
        # self.create_and_add_page(text="Hot plate")
        # hot_plate_frame = tk.Frame(self.pages["Hot plate"])
        # hot_plate_frame.grid(row=0, column=0)


        hot_plate_control_widget = HotPlateControlWidget(hot_plate_page)
        self.widgets["hot_plate"] = hot_plate_control_widget

        # self.set_grid_weights(hot_plate_control_widget)
        # self.set_grid_weights(hot_plate_frame)

    def create_speed_config_page(self, num_motors):
        """
        Create the speed configuration widgets, on the speed page of the GUI.
        """
        speed_page = self.widgets["main_widget"].add_tab("Speed")
        self.widgets["speed_page"] = speed_page

        holder_widget = QWidget(speed_page)
        label = QLabel(holder_widget, text="Currently selected length scale: ")
        self.speed_unit_label = QLabel(speed_page, text=self.widgets["length_unit_combo_box"].currentText())

        speed_unit_layout = QHBoxLayout(holder_widget)
        speed_unit_layout.addWidget(label)
        speed_unit_layout.addWidget(self.speed_unit_label)
        holder_widget.setFixedWidth(500)
        # v_layout.addWidget(self.speed_unit_label)
        v_layout = QVBoxLayout(speed_page)
        v_layout.addWidget(holder_widget)

        speed_configs_widget = QWidget(speed_page)
        motor_speed_widgets = []
        for id in range(num_motors):
            m_speed = MotorSpeedWidget(speed_configs_widget, id)
            # m_speed.grid(row=id, column=0)
            motor_speed_widgets.append(m_speed)
            v_layout.addWidget(m_speed)
        self.widgets["motor_speeds"] = motor_speed_widgets

    def create_side_widgets(self) -> None:
        """
        Create the widgets on the left side of the GUI.
        """
        motor_page = self.widgets["motor_page"]
        # print(tab)
        # side_frame = tk.Frame(page)

        side_widget = QWidget(motor_page)
        side_widget.setFixedHeight(120)
        side_widget.setFixedWidth(150)
        self.widgets["save_btn"] = QPushButton(side_widget, text="Save As")
        self.widgets["load_btn"] = QPushButton(side_widget, text="Load")

        self.widgets["length_unit_combo_box"] = QComboBox(side_widget)
        self.widgets["length_unit_combo_box"].addItems(list(self.units.keys()))

        v_layout = QVBoxLayout()
        v_layout.addWidget(self.widgets["save_btn"])
        v_layout.addWidget(self.widgets["load_btn"])
        v_layout.addWidget(self.widgets["length_unit_combo_box"])
        side_widget.setLayout(v_layout)

        motor_page.layout.addWidget(side_widget)

    def create_motor_widgets(self, num_motors) -> None:
        """
        Create the motor control widgets, and the global "Go", "Stop" buttons.

        Parameters:
            num_motors: the number of control widgets to instantiate.
        """

        motor_page = self.widgets["motor_page"]
        # main_motor_holder = QWidget(motor_page)
        # v_layout = QVBoxLayout(main_motor_holder)
        control_holder = QWidget(motor_page)
        motor_widgets = []
        control_layout = QVBoxLayout(control_holder)
        motor_layout = QHBoxLayout()
        for i in range(num_motors):
            m_ctrl = MotorControlWidget(control_holder, id=i)
            motor_layout.addWidget(m_ctrl)
            motor_widgets.append(m_ctrl)
        self.widgets["motor_page"].layout.addWidget(control_holder)
        self.widgets["motors"] = motor_widgets

        self.widgets["move_abs_all_btn"] = QPushButton(control_holder, text="Go all")
        self.widgets["motor_stop_all_btn"] = QPushButton(control_holder, text="STOP ALL")
        self.widgets["motor_stop_all_btn"].setStyleSheet('QPushButton {color: red;}')

        global_button_layout = QHBoxLayout()
        global_button_layout.addWidget(self.widgets["move_abs_all_btn"])
        global_button_layout.addWidget(self.widgets["motor_stop_all_btn"])

        control_layout.addLayout(motor_layout)
        control_layout.addLayout(global_button_layout)

    def get_zaber_unit(self):
        unit_str = self.widgets["length_unit_combo_box"].currentText()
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
            self.widgets["motors"][i].position_label.setText(formatted_num)
