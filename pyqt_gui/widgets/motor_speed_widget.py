import tkinter as tk
from .entry_widget import EntryWidget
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
        # self.validate_command = self.register(self.validate_numeric)
        # self.id_label = QLabel(self, )
        self.id_label = QLabel(self, text="Axis {} speed: ".format(self.id))

        self.speed_le = QLineEdit(self)
        self.speed_le.setAlignment(QtCore.Qt.AlignCenter)
        self.speed_le.setText("0")
        self.speed_le.setValidator(QDoubleValidator())

        h_layout = QHBoxLayout(self)
        h_layout.addWidget(self.id_label)
        h_layout.addWidget(self.speed_le)

        self.setFixedWidth(500)
        # self.speed_le = EntryWidget(self,
        #                            justify="center",
        #                            width=10,
        #                            validate="key",
        #                            validatecommand=(self.validate_command, "%P")
        #                            )
        # self.speed_ent.insert(tk.END, 0)
        # self.id_label.grid(row=0, column=0)
        # self.speed_ent.grid(row=0, column=1)

    def get(self):
        return self.speed_le.text()

    # def validate_numeric(self, value) -> bool:
    #     """
    #     Returns True if value can be casted to float, otherwise False.
    #
    #     Parameters:
    #         value - the value to test for float casting.
    #     """
    #     try:
    #         if value == "":
    #             return True
    #         float(value)
    #         return True
    #     except ValueError:
    #         return False

    def set(self, val):
        self.speed_le.setText(str(val))
