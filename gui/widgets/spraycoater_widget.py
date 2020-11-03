from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from .line_edits import DoubleLineEdit
# from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore
from tools.dicts_lists import cavro_units, zaber_length_units

class SpraycoaterWidget(QWidget):
    """
    This should house the sequences that require more than one controller.
    """
    def __init__(self, master):
        QWidget.__init__(self, master)
        self.layout = QVBoxLayout(self)
        self.layouts = []

        self.draw_nozzle_le = DoubleLineEdit(self)
        self.draw_nozzle_btn = QPushButton(self, text="Draw from nozzle")
        self.draw_nozzle_combo_box = QComboBox(self)
        self.draw_nozzle_combo_box.addItems(cavro_units)
        self.createLayout([self.draw_nozzle_le, self.draw_nozzle_combo_box, self.draw_nozzle_btn])

        self.mist_le = DoubleLineEdit(self)
        self.mist_btn = QPushButton(self, text="Spray mist")
        self.mist_combo_box = QComboBox(self)
        self.mist_combo_box.addItems(cavro_units)
        self.createLayout([self.mist_le, self.mist_combo_box, self.mist_btn])

        self.drop_and_extend_le = DoubleLineEdit(self)
        self.drop_and_extend_btn = QPushButton(self, text="Drop and extend")
        self.drop_and_extend_combo_box = QComboBox(self)
        self.drop_and_extend_combo_box.addItems(zaber_length_units.keys())
        self.createLayout([self.drop_and_extend_le, self.drop_and_extend_combo_box, self.drop_and_extend_btn])

        self.slide_loc_btns = []
        slide_loc_layout = QHBoxLayout()
        for i in range(3):
            btn = QPushButton(self, text=f"Move to slide {i}")
            btn.id = i
            # self.slide_loc_btns.append(QPushButton(self, text=f"Move to slide {i}"))
            slide_loc_layout.addWidget(btn)
            self.slide_loc_btns.append(btn)
        self.layouts.append(slide_loc_layout)

        self.dispense_and_move_btn = QPushButton(self, text="Dispense and move")
        self.createLayout([self.dispense_and_move_btn])
        # self.draw_nozzle_layout = QHBoxLayout()
        # self.draw_nozzle_layout.addWidget(self.draw_nozzle_le)
        # self.draw_nozzle_layout.addWidget(self.draw_nozzle_combo_box)
        # self.draw_nozzle_layout.addWidget(self.draw_nozzle_btn)
        # self.layout.addLayout(self.draw_nozzle_layout)

        for l in self.layouts:
            self.layout.addLayout(l)

        # l = QHBoxLayout()
        # l.addWidget(self.drop_and_extend_le)

    def createLayout(self, widgets):
        new_layout = QHBoxLayout()
        for w in widgets:
            new_layout.addWidget(w)
        self.layouts.append(new_layout)
