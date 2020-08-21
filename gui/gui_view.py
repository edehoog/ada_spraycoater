from .widgets import MotorControlWidget, MotorWidget, \
                     PeristalticWidget, HotPlateControlWidget, \
                     NIDAQWidget, ArduinoWidget


from .widgets import MainWidget
from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from gui.tools.dicts_lists import zaber_length_units
from PyQt5 import QtCore

class GUIView():
    """
    Class that handles all of the visuals and grid placements of widgets
    for the GUI.
    """
    def __init__(self, master=None, **kwargs) -> None:

        """
        Initialise the GUI, and make sure that the widgets are spaced and
        laid out properly.

        Parameters:
            master - Parent widget.
            units - dictionary of units to populate units OptionMenu.
        """

        self.master = master
        self.length_units = zaber_length_units

        self.widgets = {} # dictionary of interactive widgets

        main_widget = MainWidget(master)
        master.setCentralWidget(main_widget)
        self.widgets["main_widget"] = main_widget

        num_motors = kwargs.get("num_motors", 0)
        self.create_motion_page(num_motors)

        self.create_hot_plate_page()

        self.create_nidaq_page()

        num_relays = kwargs.get("num_relays", 0)
        self.create_arduino_page(num_relays) # 8 relays so far.

        num_peristaltic_channels = kwargs.get("num_peristaltic_channels", 0)
        self.create_peristaltic_page(num_peristaltic_channels)

        master.adjustSize()

    def create_peristaltic_page(self, num_channels):
        peristaltic_page = self.widgets["main_widget"].add_tab("Peristaltic")
        self.widgets["peristaltic_page"] = peristaltic_page
        peristaltic_widget = PeristalticWidget(peristaltic_page, num_channels)
        self.widgets["peristaltic"] = peristaltic_widget
        peristaltic_page.layout = QHBoxLayout(peristaltic_page)
        peristaltic_page.layout.addWidget(peristaltic_widget)

    def create_arduino_page(self, num_relays):
        arduino_page = self.widgets["main_widget"].add_tab("Arduino")
        self.widgets["arduino_page"] = arduino_page
        arduino_widget = ArduinoWidget(arduino_page, num_relays)
        self.widgets["arduino"] = arduino_widget
        arduino_page.layout = QHBoxLayout(arduino_page)
        arduino_page.layout.addWidget(arduino_widget)

    def create_nidaq_page(self):
        nidaq_page = self.widgets["main_widget"].add_tab("NIDAQ")
        self.widgets["nidaq_page"] = nidaq_page
        nidaq_widget = NIDAQWidget(nidaq_page)
        self.widgets["nidaq"] = nidaq_widget
        nidaq_page.layout = QVBoxLayout(nidaq_page)
        nidaq_page.layout.addWidget(nidaq_widget)
        self.widgets["nidaq_plot_combo_box"] = nidaq_widget.plot_combo_box

    def create_motion_page(self, num_motors):
        motor_page = self.widgets["main_widget"].add_tab("Motors")
        self.widgets["motor_page"] = motor_page
        motor_page.layout = QHBoxLayout(motor_page)
        motor_widget = MotorWidget(motor_page, num_motors)
        self.create_side_widgets()
        self.widgets["motor"] = motor_widget
        self.widgets["motors"] = motor_widget.motor_widgets
        motor_page.layout.addWidget(motor_widget)
        # self.create_motor_widgets(num_motors)

    def create_hot_plate_page(self):
        """
        Create and place the hot plate widget on the hot plate page tab.
        """
        hot_plate_page = self.widgets["main_widget"].add_tab("Hot plate")

        hot_plate_control_widget = HotPlateControlWidget(hot_plate_page)
        self.widgets["hot_plate"] = hot_plate_control_widget

    def create_side_widgets(self) -> None:
        """
        Create the widgets on the left side of the GUI.
        """
        motor_page = self.widgets["motor_page"]

        side_widget = QWidget(motor_page)
        side_widget.setFixedHeight(120)
        side_widget.setFixedWidth(150)
        self.widgets["save_btn"] = QPushButton(side_widget, text="Save As")
        self.widgets["load_btn"] = QPushButton(side_widget, text="Load")

        v_layout = QVBoxLayout()
        v_layout.addWidget(self.widgets["save_btn"])
        v_layout.addWidget(self.widgets["load_btn"])
        side_widget.setLayout(v_layout)

        motor_page.layout.addWidget(side_widget)

    def create_motor_widgets(self, num_motors) -> None:
        """
        Create the motor control widgets, and the global "Go", "Stop" buttons.

        Parameters:
            num_motors: the number of control widgets to instantiate.
        """

        motor_page = self.widgets["motor_page"]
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

    def set_grid_weights(self, frame) -> None:
        """ Set the grid cell weighting, so GUI looks aesthetically balanced. """
        num_cols, num_rows = frame.grid_size()
        for r in range(num_rows):
            frame.grid_rowconfigure(r, weight=1)
        for c in range(num_cols):
            frame.grid_columnconfigure(c, weight=1)
