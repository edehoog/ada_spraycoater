from .line_edits import DoubleLineEdit
from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore

from gui.tools.dicts_lists import reglo_icc_mode_map, \
                            reglo_icc_direction_bool_map, \
                            reglo_icc_volume_units, \
                            reglo_icc_flow_rate_units, \
                            reglo_icc_time_units, \
                            reglo_icc_time_to_seconds_conversion_map

class PeristalticWidget(QWidget):
    """
    Widget to control a peristaltic pump.
    Most functionality within the Reglo ICC peristaltic pump operating manual is implemented.
    """
    def __init__(self, master, num_channels, **kwargs):
        """
        Creates one control widget for each channel.
        Also creates global buttons, and deals with widget layouts.
        """
        QWidget.__init__(self, master, **kwargs)

        channel_box = QHBoxLayout()
        self.channels = {}
        for i in range(1, num_channels+1):
            self.channels[i] = ChannelWidget(self, id=i)
            channel_box.addWidget(self.channels[i])

        self.set_all_btn = QPushButton(self, text="Set all")
        self.start_all_btn = QPushButton(self, text="Start all")
        self.stop_all_btn = QPushButton(self, text="Stop all")
        self.stop_all_btn.setStyleSheet('QPushButton {color: red;}')

        global_hbox = QHBoxLayout()
        global_hbox.addWidget(self.set_all_btn)
        global_hbox.addWidget(self.start_all_btn)
        global_hbox.addWidget(self.stop_all_btn)

        self.layout = QVBoxLayout(self)
        self.layout.addLayout(channel_box)
        self.layout.addLayout(global_hbox)

    def update_mode(self, mode_list):
        """
        Update method for mode label.
        """
        for i, channel in enumerate(self.channels.values()):
            channel.mode_display.setText(str(mode_list[i]))

    def update_rpm(self, rpm_list):
        """
        Update method for rpm label.
        """
        for i, channel in enumerate(self.channels.values()):
            channel.rpm_display.setText(str(rpm_list[i]))

    def update_direction(self, direction_list):
        """
        Update method for direction label.
        """
        for i, channel in enumerate(self.channels.values()):
            channel.direction_display.setText(str(direction_list[i]))

    def update_volume(self, volume_list):
        """
        Update method for volume label.
        """
        for i, channel in enumerate(self.channels.values()):
            channel.volume_display.setText(str(volume_list[i]))

    def update_time(self, time_list):
        """
        Update method for time label.
        """
        for i, channel in enumerate(self.channels.values()):
            channel.time_display.setText(str(time_list[i]))

    def update_pause(self, pause_list):
        """
        Update method for pause label.
        """
        for i, channel in enumerate(self.channels.values()):
            channel.pause_display.setText(str(pause_list[i]))

    def update_cycles(self, cycles_list):
        """
        Update method for cycles label.
        """
        for i, channel in enumerate(self.channels.values()):
            channel.cycles_display.setText(str(cycles_list[i]))

    def export_for_save(self):
        """
        Return parameter configurations for save.
        """
        mode = {}
        rate = {}
        rate_units = {}
        direction = {}
        volume = {}
        volume_units = {}
        time = {}
        time_units = {}
        pause = {}
        pause_units = {}
        cycles = {}

        for i, channel in self.channels.items():
            mode[i] = channel.mode_combo_box.currentText()
            rate[i] = channel.rate_le.text()
            rate_units[i] = channel.rate_units_combo_box.currentText()
            direction[i] = channel.direction_combo_box.currentText()
            volume[i] = channel.volume_le.text()
            volume_units[i] = channel.volume_combo_box.currentText()
            time[i] = channel.time_le.text()
            time_units[i] = channel.time_combo_box.currentText()
            pause[i] = channel.pause_le.text()
            pause_units[i] = channel.pause_combo_box.currentText()
            cycles[i] = channel.cycles_le.text()
        export_data = { "modes": mode,
                        "rates": rate,
                        "rate_units": rate_units,
                        "directions": direction,
                        "volume": volume,
                        "volume_units": volume_units,
                        "time": time,
                        "time_units": time_units,
                        "pause": pause,
                        "pause_units": pause_units,
                        "cycles": cycles
                      }
        return export_data

    def import_data(self, d):
        """
        Load parameter configurations from dictionary.
        """
        for i, channel in self.channels.items():
            str_i = str(i)
            channel.mode_combo_box.setCurrentText(d["modes"][str_i])
            channel.rate_le.setText(d["rates"][str_i])
            channel.rate_units_combo_box.setCurrentText(d["rate_units"][str_i])
            channel.direction_combo_box.setCurrentText(d["directions"][str_i])
            channel.volume_le.setText(d["volume"][str_i])
            channel.volume_combo_box.setCurrentText(d["volume_units"][str_i])
            channel.time_le.setText(d["time"][str_i])
            channel.time_combo_box.setCurrentText(d["time_units"][str_i])
            channel.pause_le.setText(d["pause"][str_i])
            channel.pause_combo_box.setCurrentText(d["pause_units"][str_i])
            channel.cycles_le.setText(d["cycles"][str_i])


    def dummy(self, arg):
        """
        Dummy function, in case one of the getter/setters need something
        """
        pass

    def set_all(self, *args):
        """
        Trigget all settings buttons.
        """
        for channel in self.channels.values():
            for button in channel.settings_buttons:
                button.click()


class ChannelWidget(QWidget):
    """
    Controls an individual channel.
    Can probably stand to add in some accessor functions for commonly needed element access.
    """
    def __init__(self, master, id=0, **kwargs):
        """
        Does the hard lifting for creating all the GUI elements for a channel widget.
        """
        QWidget.__init__(self, master, **kwargs)
        self.id = id
        self.settings_buttons = []

        label = QLabel(self, text="Channel {}:".format(self.id))

        mode_display_label = QLabel(self, text="Mode: ")
        self.mode_display = QLabel(self)

        mode_display_hbox = QHBoxLayout()
        mode_display_hbox.addWidget(mode_display_label)
        mode_display_hbox.addWidget(self.mode_display)

        rpm_display_label = QLabel(self, text="RPM: ")
        self.rpm_display = QLabel(self)

        rpm_display_hbox = QHBoxLayout()
        rpm_display_hbox.addWidget(rpm_display_label)
        rpm_display_hbox.addWidget(self.rpm_display)

        direction_display_label = QLabel(self, text="Direction: ")
        self.direction_display = QLabel(self)

        direction_display_hbox = QHBoxLayout()
        direction_display_hbox.addWidget(direction_display_label)
        direction_display_hbox.addWidget(self.direction_display)

        volume_display_label = QLabel(self, text="Volume (mL): ")
        self.volume_display = QLabel(self)

        volume_display_hbox = QHBoxLayout()
        volume_display_hbox.addWidget(volume_display_label)
        volume_display_hbox.addWidget(self.volume_display)

        time_display_label = QLabel(self, text="Time: ")
        self.time_display = QLabel(self)

        time_display_hbox = QHBoxLayout()
        time_display_hbox.addWidget(time_display_label)
        time_display_hbox.addWidget(self.time_display)

        pause_display_label = QLabel(self, text="Pause: ")
        self.pause_display = QLabel(self)

        pause_display_hbox = QHBoxLayout()
        pause_display_hbox.addWidget(pause_display_label)
        pause_display_hbox.addWidget(self.pause_display)

        cycles_display_label = QLabel(self, text="Cycles: ")
        self.cycles_display = QLabel(self)

        cycles_display_hbox = QHBoxLayout()
        cycles_display_hbox.addWidget(cycles_display_label)
        cycles_display_hbox.addWidget(self.cycles_display)

        mode_label = QLabel(self, text="Mode: ")
        self.mode_combo_box = QComboBox(self)
        self.mode_combo_box.addItems(reglo_icc_mode_map.keys())
        self.mode_btn = QPushButton(self, text="Set")
        self.settings_buttons.append(self.mode_btn)

        mode_hbox = QHBoxLayout()
        mode_hbox.addWidget(mode_label)
        mode_hbox.addWidget(self.mode_combo_box)
        mode_hbox.addWidget(self.mode_btn)

        # Rate related items
        rate_label = QLabel(self, text="Rate: ")
        self.rate_le = DoubleLineEdit(self)
        self.rate_units_combo_box = QComboBox(self)
        self.rate_units_combo_box.addItems(reglo_icc_flow_rate_units)
        self.rate_btn = QPushButton(self, text="Set")
        self.settings_buttons.append(self.rate_btn)

        rate_hbox = QHBoxLayout()
        rate_hbox.addWidget(rate_label)
        rate_hbox.addWidget(self.rate_le)
        rate_hbox.addWidget(self.rate_units_combo_box)
        rate_hbox.addWidget(self.rate_btn)

        self.start_btn = QPushButton(self, text="Start")
        self.stop_btn = QPushButton(self, text="Stop")
        self.stop_btn.setStyleSheet('QPushButton {color: red;}')

        self.direction_combo_box = QComboBox(self)
        self.direction_combo_box.addItems(reglo_icc_direction_bool_map.keys())
        self.direction_btn = QPushButton(self, text="Set")
        self.settings_buttons.append(self.direction_btn)

        direction_hbox = QHBoxLayout()
        direction_hbox.addWidget(self.direction_combo_box)
        direction_hbox.addWidget(self.direction_btn)

        volume_label = QLabel(self, text="Volume: ")
        self.volume_le = DoubleLineEdit(self)
        self.volume_combo_box = QComboBox(self)
        self.volume_combo_box.addItems(reglo_icc_volume_units)
        self.volume_btn = QPushButton(self, text="Set")
        self.settings_buttons.append(self.volume_btn)

        volume_hbox = QHBoxLayout()
        volume_hbox.addWidget(volume_label)
        volume_hbox.addWidget(self.volume_le)
        volume_hbox.addWidget(self.volume_combo_box)
        volume_hbox.addWidget(self.volume_btn)

        time_label = QLabel(self, text="Time: ")
        self.time_le = DoubleLineEdit(self)
        self.time_btn = QPushButton(self, text="Set")
        self.time_combo_box = QComboBox(self)
        self.time_combo_box.addItems(reglo_icc_time_units)
        self.settings_buttons.append(self.time_btn)

        time_hbox = QHBoxLayout()
        time_hbox.addWidget(time_label)
        time_hbox.addWidget(self.time_le)
        time_hbox.addWidget(self.time_combo_box)
        time_hbox.addWidget(self.time_btn)

        pause_label = QLabel(self, text="Pause: ")
        self.pause_le = DoubleLineEdit(self)
        self.pause_btn = QPushButton(self, text="Set")
        self.pause_combo_box = QComboBox(self)
        self.pause_combo_box.addItems(reglo_icc_time_units)
        self.settings_buttons.append(self.pause_btn)

        pause_hbox = QHBoxLayout()
        pause_hbox.addWidget(pause_label)
        pause_hbox.addWidget(self.pause_le)
        pause_hbox.addWidget(self.pause_combo_box)
        pause_hbox.addWidget(self.pause_btn)

        cycles_label = QLabel(self, text="Cycles: ")
        self.cycles_le = DoubleLineEdit(self)
        self.cycles_btn = QPushButton(self, text="Set")
        self.settings_buttons.append(self.cycles_btn)

        cycles_hbox = QHBoxLayout()
        cycles_hbox.addWidget(cycles_label)
        cycles_hbox.addWidget(self.cycles_le)
        cycles_hbox.addWidget(self.cycles_btn)

        self.layout = QVBoxLayout(self)
        self.layout.addWidget(label)
        # self.layout.addLayout(running_hbox)
        self.layout.addLayout(mode_display_hbox)
        self.layout.addLayout(rpm_display_hbox)
        self.layout.addLayout(direction_display_hbox)
        self.layout.addLayout(volume_display_hbox)
        self.layout.addLayout(time_display_hbox)
        self.layout.addLayout(pause_display_hbox)
        self.layout.addLayout(cycles_display_hbox)
        self.layout.addLayout(mode_hbox)
        self.layout.addLayout(rate_hbox)
        self.layout.addWidget(self.start_btn)
        self.layout.addWidget(self.stop_btn)
        self.layout.addLayout(direction_hbox)
        self.layout.addLayout(volume_hbox)
        self.layout.addLayout(time_hbox)
        self.layout.addLayout(pause_hbox)
        self.layout.addLayout(cycles_hbox)

    def is_clockwise(self):
        """
        Convenience method for checking direction of channel.
        """
        return reglo_icc_direction_bool_map[self.direction_combo_box.currentText()]
