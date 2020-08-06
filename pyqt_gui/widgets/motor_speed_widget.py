from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore

class MotorSpeedWidget(QWidget):
    """
    Widget containing a label and an entry.
    """
    def __init__(self, master, id, **kwargs):
        QWidget.__init__(self, master, **kwargs)
        self.id = id
        self.id_label = QLabel(self, text="Axis {} speed: ".format(self.id))

        self.speed_le = QLineEdit(self)
        self.speed_le.setAlignment(QtCore.Qt.AlignCenter)
        self.speed_le.setText("0")
        self.speed_le.setValidator(QDoubleValidator())

        h_layout = QHBoxLayout(self)
        h_layout.addWidget(self.id_label)
        h_layout.addWidget(self.speed_le)

        self.setFixedWidth(500)

    def get(self):
        return self.speed_le.text()

    def set(self, val):
        self.speed_le.setText(str(val))
