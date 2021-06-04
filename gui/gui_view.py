from .widgets import MotorWidget, \
                     PeristalticWidget, HotPlateControlWidget, \
                     NIDAQWidget, ArduinoWidget, \
                     CavroWidget, SpraycoaterWidget, FilmingWidget


from .widgets import MainWidget
from PyQt5.QtWidgets import QVBoxLayout, QHBoxLayout, QAction
from src.spraycoater.tools.dicts_lists import zaber_length_units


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
            motor_axis_types - type of axis for each motor ( 1 = LINEAR, 2 = ROTARY)
        """
        self.controllers = kwargs.get("controllers")
        self.master = master
        self.length_units = zaber_length_units

        self.widgets = {} # dictionary of interactive widgets
        self.actions = {}
        self.controller_keys = kwargs.get("controller_keys")

        main_widget = MainWidget(master)
        master.setCentralWidget(main_widget)
        self.widgets["main_widget"] = main_widget

        num_motors = kwargs.get("num_motors", 0)
        motor_types = kwargs.get("motor_axis_types")
        self.create_motion_page(num_motors, motor_types)
        self.widgets["motors"].set_axis_types(motor_types)

        axis_names = kwargs.get("motor_axis_names")
        self.widgets["motors"].set_axis_names(axis_names)

        # self.create_hot_plate_page()

        task_keys = kwargs.get("task_keys", [])
        data_len = kwargs.get("nidaq_data_len", 2)
        self.create_nidaq_page(task_keys, data_len)

        num_relays = kwargs.get("num_relays", 0)
        self.create_arduino_page(num_relays) # 8 relays so far.

        # num_peristaltic_channels = kwargs.get("num_peristaltic_channels", 0)
        # self.create_peristaltic_page(num_peristaltic_channels)

        self.create_cavro_page(kwargs.get("num_cavro_pumps", 0))
        self.create_spraycoater_page()
        self.create_filming_page()

        master.adjustSize()

    def create_spraycoater_page(self):
        spraycoater_page = self.widgets["main_widget"].add_tab("Spraycoater")
        self.widgets["spraycoater_page"] = spraycoater_page
        spraycoater_widget = SpraycoaterWidget(spraycoater_page)
        self.widgets["spraycoater"] = spraycoater_widget

    def create_filming_page(self):
        filming_page = self.widgets["main_widget"].add_tab("Filming")
        self.widgets["filming_page"] = filming_page
        filming_widget = FilmingWidget(filming_page, self.controllers["spraycoater"])
        self.widgets["filming"] = filming_widget

    def create_cavro_page(self, num_cavro):
        cavro_page = self.widgets["main_widget"].add_tab("Cavro")
        self.widgets["cavro_page"] = cavro_page
        cavro_widget = CavroWidget(cavro_page, num_cavro)
        self.widgets["cavro"] = cavro_widget
        self.widgets["cavros"] = cavro_widget.cavro_widgets

    def create_peristaltic_page(self, num_channels):
        peristaltic_page = self.widgets["main_widget"].add_tab("Peristaltic")
        self.widgets["peristaltic_page"] = peristaltic_page
        peristaltic_widget = PeristalticWidget(peristaltic_page, num_channels)
        self.widgets["peristaltic"] = peristaltic_widget
        peristaltic_page.layout = QHBoxLayout(peristaltic_page)
        peristaltic_page.layout.addWidget(peristaltic_widget)

    def create_arduino_page(self, num_relays):
        """
        Creates the page for the ArduinoWidget and the widget itself, and adds them to self.widgets.
        """
        arduino_page = self.widgets["main_widget"].add_tab("Arduino")
        self.widgets["arduino_page"] = arduino_page
        arduino_widget = ArduinoWidget(arduino_page, num_relays)
        self.widgets["arduino"] = arduino_widget
        arduino_page.layout = QHBoxLayout(arduino_page)
        arduino_page.layout.addWidget(arduino_widget)

    def create_nidaq_page(self, task_keys, data_len):
        """
        Creates the page for the NIDAQWidget and the widget itself, and adds them to self.widgets.
        """
        nidaq_page = self.widgets["main_widget"].add_tab("NIDAQ")
        self.widgets["nidaq_page"] = nidaq_page
        nidaq_widget = NIDAQWidget(nidaq_page, task_keys, data_len)
        self.widgets["nidaq"] = nidaq_widget
        nidaq_page.layout = QVBoxLayout(nidaq_page)
        nidaq_page.layout.addWidget(nidaq_widget)

    def create_motion_page(self, num_motors, motor_types):
        """
        Creates the page for the MotorWidget and the widget itself, and adds them to self.widgets.
        """
        motor_page = self.widgets["main_widget"].add_tab("Motors")
        self.widgets["motor_page"] = motor_page
        motor_page.layout = QHBoxLayout(motor_page)
        motor_widget = MotorWidget(motor_page, motor_types, num_motors)
        self.create_menu_bar()
        self.widgets["motors"] = motor_widget
        motor_page.layout.addWidget(motor_widget)

    def create_hot_plate_page(self):
        """
        Create and place the hot plate widget on the hot plate page tab.
        """
        hot_plate_page = self.widgets["main_widget"].add_tab("Hot plate")

        hot_plate_control_widget = HotPlateControlWidget(hot_plate_page)
        self.widgets["hot_plate"] = hot_plate_control_widget

    def create_menu_bar(self) -> None:
        """
        Create the widgets on the left side of the GUI.
        """
        self.menu_bar = self.master.menuBar()

        file_menu = self.menu_bar.addMenu("&File")

        save_action = QAction("Save")
        save_action.setShortcut("Ctrl+S")
        save_action.setStatusTip("Save fields to file.")
        self.actions["save"] = save_action
        file_menu.addAction(save_action)

        load_action = QAction("Load")
        load_action.setShortcut("Ctrl+O")
        load_action.setStatusTip("Load fields from file.")
        self.actions["load"] = load_action
        file_menu.addAction(load_action)
