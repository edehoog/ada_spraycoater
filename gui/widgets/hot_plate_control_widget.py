from .line_edits import DoubleLineEdit
from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore

from tools.dicts_lists import hot_plate_temp_units

class HotPlateControlWidget(QWidget):
    """
    Controller for the Torrey-Pines HP60 scientific hot plate.
    """
    def __init__(self, master, **kwargs) -> None:
        """
        Constructor for the HotPlateControlWidget. Creates a info_holder frame and a control_holder frame.
        info_holder will display the current settings for the hot plate, while control_holder will be used for setting new parameters.
        """
        QWidget.__init__(self, master, **kwargs)
        self.settings_buttons = []
        info_holder = self.create_info_frame()
        control_holder = self.create_control_frame()
        top_half_widget = QWidget(self)
        top_half = QHBoxLayout(top_half_widget)
        top_half.addWidget(info_holder)
        top_half.addWidget(control_holder)

        global_button_holder = self.create_global_button_frame()

        v_box = QVBoxLayout(self)
        v_box.addWidget(top_half_widget)
        v_box.addWidget(global_button_holder)

    def create_info_frame(self):
        """
        info_holder to display serial number, selected unit, temperature setpoint, ramp setpoint, detected temperatures,
        and timer details.
        """
        # Widget creation
        ## Information display on left side

        info_holder = QWidget(self)
        serial_number_label = QLabel(info_holder, text= "SN: ")
        self.serial_number_display = QLabel(info_holder, text="")
        sn_box = QHBoxLayout()
        sn_box.addWidget(serial_number_label)
        sn_box.addWidget(self.serial_number_display)

        unit_label = QLabel(info_holder, text = "Temperature Units: ")
        self.unit_display = QLabel(info_holder, text="")
        unit_box = QHBoxLayout()
        unit_box.addWidget(unit_label)
        unit_box.addWidget(self.unit_display)

        plate_temp_label = QLabel(info_holder, text="Plate temp (meas.): ")
        self.plate_temp_display = QLabel(info_holder, text="")
        plate_box = QHBoxLayout()
        plate_box.addWidget(plate_temp_label)
        plate_box.addWidget(self.plate_temp_display)

        probe_temp_label = QLabel(info_holder, text="Probe temp (meas.): ")
        self.probe_temp_display = QLabel(info_holder, text="")
        probe_box = QHBoxLayout()
        probe_box.addWidget(probe_temp_label)
        probe_box.addWidget(self.probe_temp_display)

        current_target_temp_label = QLabel(info_holder, text="Target temp: ")
        self.current_target_temp_display = QLabel(info_holder, text="")
        target_temp_box = QHBoxLayout()
        target_temp_box.addWidget(current_target_temp_label)
        target_temp_box.addWidget(self.current_target_temp_display)

        current_target_ramp_label = QLabel(info_holder, text="Target ramp: ")
        self.current_target_ramp_display = QLabel(info_holder, text="")
        target_ramp_box = QHBoxLayout()
        target_ramp_box.addWidget(current_target_ramp_label)
        target_ramp_box.addWidget(self.current_target_ramp_display)

        current_timer_label = QLabel(info_holder, text="Timer: ")
        self.timer_display = QLabel(info_holder, text="")
        timer_box = QHBoxLayout()
        timer_box.addWidget(current_timer_label)
        timer_box.addWidget(self.timer_display)

        v_layout = QVBoxLayout(info_holder)
        v_layout.addLayout(sn_box)
        v_layout.addLayout(unit_box)
        v_layout.addLayout(plate_box)
        v_layout.addLayout(probe_box)
        v_layout.addLayout(target_temp_box)
        v_layout.addLayout(target_ramp_box)
        v_layout.addLayout(timer_box)

        return info_holder

    def create_control_frame(self):
        """
        control_holder to display widgets for setting new parameters such as setpoints, units, and timer.
        """

        control_holder = QWidget(self)

        set_unit_label = QLabel(control_holder, text="Set units: ")
        self.unit_combo_box = QComboBox()
        # self.unit_combo_box.addItems(["Celcius", "Fahrenheit"])
        self.unit_combo_box.addItems(hot_plate_temp_units)
        self.set_unit_btn = QPushButton(control_holder, text="Set")
        self.settings_buttons.append(self.set_unit_btn)
        unit_box = QHBoxLayout()
        unit_box.addWidget(set_unit_label)
        unit_box.addWidget(self.unit_combo_box)
        unit_box.addWidget(self.set_unit_btn)

        set_target_temp_label = QLabel(control_holder, text="Set temp. (°): ")
        self.set_target_temp_le = DoubleLineEdit(control_holder)
        self.set_target_temp_btn = QPushButton(control_holder, text="Set")
        self.settings_buttons.append(self.set_target_temp_btn)
        temp_box = QHBoxLayout()
        temp_box.addWidget(set_target_temp_label)
        temp_box.addWidget(self.set_target_temp_le)
        temp_box.addWidget(self.set_target_temp_btn)

        set_target_ramp_label = QLabel(control_holder, text="Set ramp (°/hour): ")
        self.set_target_ramp_le = DoubleLineEdit(control_holder)
        self.set_target_ramp_btn = QPushButton(control_holder, text="Set")
        self.settings_buttons.append(self.set_target_ramp_btn)
        ramp_box = QHBoxLayout()
        ramp_box.addWidget(set_target_ramp_label)
        ramp_box.addWidget(self.set_target_ramp_le)
        ramp_box.addWidget(self.set_target_ramp_btn)

        set_timer_label = QLabel(control_holder, text="Timer (hhmmss): ")
        self.set_timer_le = DoubleLineEdit(control_holder)
        self.set_timer_btn = QPushButton(control_holder, text="Set")
        self.settings_buttons.append(self.set_timer_btn)
        timer_box = QHBoxLayout()
        timer_box.addWidget(set_timer_label)
        timer_box.addWidget(self.set_timer_le)
        timer_box.addWidget(self.set_timer_btn)

        vbox = QVBoxLayout(control_holder)
        vbox.addLayout(unit_box)
        vbox.addLayout(temp_box)
        vbox.addLayout(ramp_box)
        vbox.addLayout(timer_box)

        return control_holder

    def create_global_button_frame(self):
        """
        Global button frame houses set_all and stop buttons.
        """
        global_button_holder = QWidget(self)
        self.set_all_btn = QPushButton(global_button_holder, text="Set all")
        self.stop_btn = QPushButton(global_button_holder, text="Stop")
        self.stop_btn.setStyleSheet('QPushButton {color: red;}')

        h_box = QHBoxLayout(global_button_holder)
        h_box.addWidget(self.set_all_btn)
        h_box.addWidget(self.stop_btn)

        return global_button_holder

    def export_for_save(self):
        """
        Return parameter configurations for save.
        """
        set_units = self.unit_combo_box.currentText()
        set_temp = self.set_target_temp_le.text()
        set_ramp = self.set_target_ramp_le.text()
        timer = self.set_timer_le.text()

        export_data = { "units": set_units,
                        "set_temp": set_temp,
                        "set_ramp": set_ramp,
                        "set_timer": timer
                      }
        return export_data

    def import_data(self, d):
        """
        Load parameter configurations from dictionary.
        """
        self.unit_combo_box.setCurrentText(d["units"])
        self.set_target_temp_le.setText(d["set_temp"])
        self.set_target_ramp_le.setText(d["set_ramp"])
        self.set_timer_le.setText(d["set_timer"])

    def set_all(self):
        """
        Triggers all settings buttons on the widget. Useful for batch setting after load.
        """
        for button in self.settings_buttons:
            button.click()
