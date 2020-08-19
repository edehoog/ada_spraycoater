from .line_edits import DoubleLineEdit
from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore

flow_rate_units = ["rpm", "uL/min", "mL/min", "L/min"]
volume_units = ["uL", "mL", "L"]

class PeristalticWidget(QWidget):
    def __init__(self, master, num_channels, **kwargs):
        QWidget.__init__(self, master, **kwargs)
        channel_box = QHBoxLayout()
        self.channels = {}
        for i in range(1, num_channels+1):
            self.channels[i] = ChannelWidget(self, id=i)
            channel_box.addWidget(self.channels[i])
        self.layout = QVBoxLayout(self)
        self.layout.addLayout(channel_box)

class ChannelWidget(QWidget):
    def __init__(self, master, id=0, **kwargs):
        QWidget.__init__(self, master, **kwargs)
        self.id = id

        label = QLabel(self, text="Channel {}:".format(self.id))

        rate_label = QLabel(self, text="Rate: ")
        self.rate_le = DoubleLineEdit(self)
        self.rate_units_combo_box = QComboBox(self)
        self.rate_units_combo_box.addItems(flow_rate_units)

        rate_hbox = QHBoxLayout()
        rate_hbox.addWidget(rate_label)
        rate_hbox.addWidget(self.rate_le)
        rate_hbox.addWidget(self.rate_units_combo_box)



        self.layout = QVBoxLayout(self)
        self.layout.addWidget(label)
        self.layout.addLayout(rate_hbox)

