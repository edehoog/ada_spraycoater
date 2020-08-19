from .line_edits import DoubleLineEdit
from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore

flow_rate_units = ["rpm", "uL/min", "mL/min", "L/min"]
volume_units = ["uL", "mL", "L"]
direction_bool_map = {"Clockwise": True, "Counter-clockwise": False}

class PeristalticWidget(QWidget):
    def __init__(self, master, num_channels, **kwargs):
        QWidget.__init__(self, master, **kwargs)

        channel_box = QHBoxLayout()
        self.channels = {}
        for i in range(1, num_channels+1):
            self.channels[i] = ChannelWidget(self, id=i)
            channel_box.addWidget(self.channels[i])

        self.start_all_btn = QPushButton(self, text="Start all")
        self.stop_all_btn = QPushButton(self, text="Stop all")

        global_hbox = QHBoxLayout()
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

        # Rate related items
        rate_label = QLabel(self, text="Rate: ")
        self.rate_le = DoubleLineEdit(self)
        self.rate_units_combo_box = QComboBox(self)
        self.rate_units_combo_box.addItems(flow_rate_units)
        self.rate_btn = QPushButton(self, text="Set")

        #
        rate_hbox = QHBoxLayout()
        rate_hbox.addWidget(rate_label)
        rate_hbox.addWidget(self.rate_le)
        rate_hbox.addWidget(self.rate_units_combo_box)
        rate_hbox.addWidget(self.rate_btn)

        self.start_btn = QPushButton(self, text="Start")
        self.stop_btn = QPushButton(self, text="Stop")

        self.direction_combo_box = QComboBox(self)
        self.direction_combo_box.addItems(direction_bool_map.keys())
        self.direction_btn = QPushButton(self, text="Set")

        direction_hbox = QHBoxLayout()
        direction_hbox.addWidget(self.direction_combo_box)
        direction_hbox.addWidget(self.direction_btn)

        volume_label = QLabel(self, text="Volume")
        volume_le = DoubleLineEdit(self)
        volume_btn = QPushButton(self, text="Set")


        self.layout = QVBoxLayout(self)
        self.layout.addWidget(label)
        self.layout.addLayout(rate_hbox)
        self.layout.addWidget(self.start_btn)
        self.layout.addWidget(self.stop_btn)
        self.layout.addLayout(direction_hbox)

    def is_clockwise(self):
        return direction_bool_map[self.direction_combo_box.currentText()]