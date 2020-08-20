from PyQt5.QtWidgets import QLineEdit
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore

class IntLineEdit(QLineEdit):
    def __init__(self, master, **kwargs):
        QLineEdit.__init__(self, master, **kwargs)
        self.setAlignment(QtCore.Qt.AlignCenter)
        self.setText("0")
        self.setValidator(QIntValidator())

class DoubleLineEdit(QLineEdit):
    def __init__(self, master, **kwargs):
        QLineEdit.__init__(self, master, **kwargs)
        self.setAlignment(QtCore.Qt.AlignCenter)
        self.setText("0")
        self.setValidator(QDoubleValidator())
