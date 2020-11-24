from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from PyQt5.QtWidgets import QMainWindow, QApplication
from pyqtgraph import GraphicsLayoutWidget, mkPen
from .line_edits import DoubleLineEdit, IntLineEdit
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore
from tools.dicts_lists import cavro_units, zaber_length_units
import time

from tools.dicts_lists import kelly_colours

class MultiLineSetupWidget(QMainWindow):
    """
    Widget for opening a window and prompting for multi_line spray params.
    """
    def __init__(self, master=None, **kwargs):
        QMainWindow.__init__(self, master, **kwargs)
        widget = QWidget(self)
        self.setCentralWidget(widget)
        self.layout = QVBoxLayout(widget)
        self.layouts = []
        self.setWindowTitle("Multi-line setup")
        # label = QLabel(self, text="Multi-line setup")
        # self.createLayout([label])

        # Spray travels
        spray_length_x_label = QLabel(self, text="X travel: ")
        self.spray_length_x_le = DoubleLineEdit(self)
        self.spray_length_x_combo_box = QComboBox(self)
        self.spray_length_x_combo_box.addItems(zaber_length_units.keys())
        self.spray_length_x_combo_box.setCurrentText("cm")
        self.createLayout([spray_length_x_label, self.spray_length_x_le, self.spray_length_x_combo_box])

        spray_length_y_label = QLabel(self, text="Y travel: ")
        self.spray_length_y_le = DoubleLineEdit(self)
        self.spray_length_y_combo_box = QComboBox(self)
        self.spray_length_y_combo_box.addItems(zaber_length_units.keys())
        self.spray_length_y_combo_box.setCurrentText("cm")
        self.createLayout([spray_length_y_label, self.spray_length_y_le, self.spray_length_y_combo_box])

        spray_time_label = QLabel(self, text="Spray time (s): ")
        self.spray_time_le = DoubleLineEdit(self)
        self.createLayout([spray_time_label, self.spray_time_le])

        spray_rate_label = QLabel(self, text="Spray rate: ")
        self.spray_rate_le = DoubleLineEdit(self)
        self.spray_rate_combo_box = QComboBox(self)
        self.spray_rate_combo_box.addItems(cavro_units)
        spray_rate_label_2 = QLabel(self, text="/s")
        self.createLayout([spray_rate_label, self.spray_rate_le, self.spray_rate_combo_box, spray_rate_label_2])

        x_inc_label = QLabel(self, text="X increment: ")
        self.x_inc_le = DoubleLineEdit(self)
        self.x_inc_combo_box = QComboBox(self)
        self.x_inc_combo_box.addItems(zaber_length_units.keys())
        self.x_inc_combo_box.setCurrentText("cm")
        self.createLayout([x_inc_label, self.x_inc_le, self.x_inc_combo_box])

        y_inc_label = QLabel(self, text="Y increment: ")
        self.y_inc_le = DoubleLineEdit(self)
        self.y_inc_combo_box = QComboBox(self)
        self.y_inc_combo_box.addItems(zaber_length_units.keys())
        self.y_inc_combo_box.setCurrentText("cm")
        self.createLayout([y_inc_label, self.y_inc_le, self.y_inc_combo_box])

        z_height_label = QLabel(self, text="Z Height: ")
        self.z_height_le = DoubleLineEdit(self)
        self.z_height_combo_box = QComboBox(self)
        self.z_height_combo_box.addItems(zaber_length_units.keys())
        self.z_height_combo_box.setCurrentText("cm")
        self.createLayout([z_height_label, self.z_height_le, self.z_height_combo_box])

        z2_height_label = QLabel(self, text="Z2 Height: ")
        self.z2_height_le = DoubleLineEdit(self)
        self.z2_height_combo_box = QComboBox(self)
        self.z2_height_combo_box.addItems(zaber_length_units.keys())
        self.z2_height_combo_box.setCurrentText("cm")
        self.createLayout([z2_height_label, self.z2_height_le, self.z2_height_combo_box])

        num_lines_label = QLabel(self, text="Number of lines: ")
        self.num_lines_le = IntLineEdit(self)
        self.createLayout([num_lines_label, self.num_lines_le])

        self.accept_btn = QPushButton(self, text="Accept")
        self.cancel_btn = QPushButton(self, text="Cancel")
        self.cancel_btn.clicked.connect(self.hide)
        self.createLayout([self.accept_btn, self.cancel_btn])

        for l in self.layouts:
            self.layout.addLayout(l)

    def createLayout(self, widgets):
        new_layout = QHBoxLayout()
        for w in widgets:
            new_layout.addWidget(w)
        self.layouts.append(new_layout)
