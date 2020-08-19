from .line_edits import DoubleLineEdit
from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore

from gui.tools.dicts_lists import reglo_icc_mode_map, \
                            reglo_icc_direction_bool_map, \
                            reglo_icc_volume_units, \
                            reglo_icc_flow_rate_units, \
                            reglo_icc_time_units

class PeristalticWidget(QWidget):
    def __init__(self, master, num_channels, **kwargs):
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

class ChannelWidget(QWidget):
    def __init__(self, master, id=0, **kwargs):
        QWidget.__init__(self, master, **kwargs)
        self.id = id

        label = QLabel(self, text="Channel {}:".format(self.id))

        mode_label = QLabel(self, text="Mode: ")
        self.mode_combo_box = QComboBox(self)
        self.mode_combo_box.addItems(reglo_icc_mode_map.keys())
        self.mode_btn = QPushButton(self, text="Set")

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

        direction_hbox = QHBoxLayout()
        direction_hbox.addWidget(self.direction_combo_box)
        direction_hbox.addWidget(self.direction_btn)

        volume_label = QLabel(self, text="Volume: ")
        self.volume_le = DoubleLineEdit(self)
        self.volume_combo_box = QComboBox(self)
        self.volume_combo_box.addItems(reglo_icc_volume_units)
        self.volume_btn = QPushButton(self, text="Set")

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

        time_hbox = QHBoxLayout()
        time_hbox.addWidget(time_label)
        time_hbox.addWidget(self.time_le)
        time_hbox.addWidget(self.time_combo_box)
        time_hbox.addWidget(self.time_btn)

        self.layout = QVBoxLayout(self)
        self.layout.addWidget(label)
        self.layout.addLayout(mode_hbox)
        self.layout.addLayout(rate_hbox)
        self.layout.addWidget(self.start_btn)
        self.layout.addWidget(self.stop_btn)
        self.layout.addLayout(direction_hbox)
        self.layout.addLayout(volume_hbox)
        self.layout.addLayout(time_hbox)

    def is_clockwise(self):
        return reglo_icc_direction_bool_map[self.direction_combo_box.currentText()]
