from PyQt5.QtWidgets import QLineEdit, QWidget, QHBoxLayout, QLabel, QPushButton
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore

class IntLineEdit(QLineEdit):
    """
    Convenience class.
    A line edit that only allows integer input.
    """
    def __init__(self, master, **kwargs):
        QLineEdit.__init__(self, master, **kwargs)
        self.setAlignment(QtCore.Qt.AlignCenter)
        self.setText("0")
        self.setValidator(QIntValidator())

class DoubleLineEdit(QLineEdit):
    """
    Convenience class.
    A line edit that only allows double input.
    """
    def __init__(self, master, **kwargs):
        QLineEdit.__init__(self, master, **kwargs)
        self.setAlignment(QtCore.Qt.AlignCenter)
        self.setText("0")
        self.setValidator(QDoubleValidator())

class PlusMinusLineEdit(QWidget):
    def __init__(self, master, label, **kwargs):
        QWidget.__init__(self, master, **kwargs)
        layout = QHBoxLayout()
        self.label = QLabel(self, text=label)
        layout.addWidget(self.label)
        self.minus_button = QPushButton(self, text="-")
        self.minus_button.setMaximumWidth(20)
        layout.addWidget(self.minus_button)
        self.le = DoubleLineEdit(self, **kwargs)
        layout.addWidget(self.le)
        self.plus_button = QPushButton(self, text="+")
        self.plus_button.setMaximumWidth(20)
        layout.addWidget(self.plus_button)
        self.setLayout(layout)

class GoLineEdit(QWidget):
    def __init__(self, master, label, **kwargs):
        QWidget.__init__(self, master, **kwargs)
        layout = QHBoxLayout()
        self.label = QLabel(self, text=label)
        layout.addWidget(self.label)
        self.le = DoubleLineEdit(self, **kwargs)
        layout.addWidget(self.le)
        self.go_button = QPushButton(self, text="Go")
        # self.go_button.setMaximumWidth(20)
        layout.addWidget(self.go_button)
        self.setLayout(layout)
