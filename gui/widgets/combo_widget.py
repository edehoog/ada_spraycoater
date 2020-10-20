from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from .line_edits import DoubleLineEdit
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore

class ComboWidget(QWidget):
    """
    This should house the sequences that require more than one controller.
    """
    def __init__(self, master):
        QWidget.__init__(self, master)
        self.layout = QVBoxLayout(self)

        self.draw_nozzle_btn = QPushButton(self, "Draw from nozzle")
