from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from .line_edits import DoubleLineEdit
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore
from tools.dicts_lists import cavro_units

class ComboWidget(QWidget):
    """
    This should house the sequences that require more than one controller.
    """
    def __init__(self, master):
        QWidget.__init__(self, master)
        self.layout = QVBoxLayout(self)

        self.draw_nozzle_le = DoubleLineEdit(self)
        self.draw_nozzle_btn = QPushButton(self, text="Draw from nozzle")
        self.draw_nozzle_combo_box = QComboBox(self)
        self.draw_nozzle_combo_box.addItems(cavro_units)

        self.draw_nozzle_layout = QHBoxLayout()
        self.draw_nozzle_layout.addWidget(self.draw_nozzle_le)
        self.draw_nozzle_layout.addWidget(self.draw_nozzle_combo_box)
        self.draw_nozzle_layout.addWidget(self.draw_nozzle_btn)
        self.layout.addLayout(self.draw_nozzle_layout)
