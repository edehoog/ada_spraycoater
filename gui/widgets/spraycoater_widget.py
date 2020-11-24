from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from .line_edits import DoubleLineEdit
# from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore
from tools.dicts_lists import cavro_units, zaber_length_units
from .multiline_setup_widget import MultiLineSetupWidget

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
        self.mist_power_le = DoubleLineEdit(self)
        self.mist_power_combo_box = QComboBox(self)
        self.mist_power_combo_box.addItems(cavro_units)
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
            btn = QPushButton(self, text=f"Move to slide {i+1}")
            btn.id = i
            # self.slide_loc_btns.append(QPushButton(self, text=f"Move to slide {i}"))
            slide_loc_layout.addWidget(btn)
            self.slide_loc_btns.append(btn)
        self.layouts.append(slide_loc_layout)

        self.sample_loc_btns = []
        sample_loc_layout = QHBoxLayout()
        for i in range(1, 6):
            btn = QPushButton(self, text=f"Move to tray {i}")
            btn.id = i
            # self.sample_loc_btns.append(QPushButton(self, text=f"Move to slide {i}"))
            sample_loc_layout.addWidget(btn)
            self.sample_loc_btns.append(btn)
        self.layouts.append(sample_loc_layout)

        dispense_and_move_x_label = QLabel(self, text="x (cm):")
        self.dispense_and_move_x_le = DoubleLineEdit(self)
        dispense_and_move_y_label = QLabel(self, text="y (cm):")
        self.dispense_and_move_y_le = DoubleLineEdit(self)
        dispense_and_move_t_label = QLabel(self, text="time (s):")
        self.dispense_and_move_t_le = DoubleLineEdit(self)
        dispense_and_move_r_label = QLabel(self, text="mL/s:")
        self.dispense_and_move_r_le = DoubleLineEdit(self)
        self.dispense_and_move_btn = QPushButton(self, text="Dispense and move")
        self.dispense_and_move_x_le.setMaximumWidth(80)
        self.dispense_and_move_y_le.setMaximumWidth(80)
        self.dispense_and_move_t_le.setMaximumWidth(80)
        self.dispense_and_move_r_le.setMaximumWidth(80)
        self.createLayout([dispense_and_move_x_label,
                           self.dispense_and_move_x_le,
                           dispense_and_move_y_label,
                           self.dispense_and_move_y_le,
                           dispense_and_move_t_label,
                           self.dispense_and_move_t_le,
                           dispense_and_move_r_label,
                           self.dispense_and_move_r_le,
                           self.dispense_and_move_btn])

        self.dispense_on_all_btn = QPushButton(self, text="Dispense on all slides")
        self.createLayout([self.dispense_on_all_btn])

        self.multi_line_btn = QPushButton(self, text="Mutli-line setup")
        # self.multi_line_widget = MultiLineSetupWidget(self)
        self.multi_line_widget = MultiLineSetupWidget(self)
        # self.multi_line_widget.hide()
        # self.multi_line_widget.show()
        self.createLayout([self.multi_line_btn])

        # Button for running the spray script
        spray_script_label = QLabel(self, text="Run:")
        self.spray_script_le = DoubleLineEdit(self)
        self.spray_script_btn = QPushButton(self, text="Run spray script")
        self.createLayout([spray_script_label, self.spray_script_le, self.spray_script_btn])

        for l in self.layouts:
            self.layout.addLayout(l)

    def createLayout(self, widgets):
        new_layout = QHBoxLayout()
        for w in widgets:
            new_layout.addWidget(w)
        self.layouts.append(new_layout)
