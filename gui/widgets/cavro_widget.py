from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from .line_edits import DoubleLineEdit
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore
from tools.dicts_lists import cavro_units

class CavroWidget(QWidget):
    def __init__(self, master, num_cavro):
        QWidget.__init__(self, master)
        self.layout = QVBoxLayout(self)
        pump_layout = QHBoxLayout()
        self.cavro_widgets = []
        for i in range(num_cavro):
            p_ctrl = CavroControlWidget(self, id=i)
            pump_layout.addWidget(p_ctrl)
            self.cavro_widgets.append(p_ctrl)
        self.layout.addLayout(pump_layout)

class CavroControlWidget(QWidget):
    """
    Class for the control of a linear stage.
    Having full control of a stage means:
      - Moving the stage in arbitrary increments.
      - Jogging the stage at an arbitrary speed.
      - Moving the stage to an absolute location.
      - Homing the stage.
      - Getting/Setting speed parameters
      - Providing some kind of update regarding the stage"s current positon.
      - Some kind of unit selection for length units (native, cm, mm, etc.
      - Stop button

    Class attributes:
        master - Parent to this widget, should be a QWidget.
        id - the ID connected to the motor. Used as an index when looking for
             a specific axis.
        pos_btn - QPushButton for moving in the positive direction.
        inc_le - QLineEdit to set increment amounts.
        jog_check - QCheckbox for toggling jogging.
        neg_btn - QPushButton for moving in the negative direction.
        move_abs_ent - QLineEdit to set position to move to.
        move_abs_btn - QPushButton to trigger the absolute move.
        stop_btn - QPushButton to trigger an axis to stop.
    """
    def __init__(self, master, id=0, **kwargs) -> None:
        """
        Initializing the widget, and calling the inherited constructor.

        Parameters:
            master - Parent to this widget, should be a Qwidget.
            motor_type - Type of motor, int (1 = LINEAR, 2 = ROTARY)
        """
        self.id = id
        QWidget.__init__(self, master, **kwargs)
        self.settings_buttons = []

        self.home_btn = QPushButton(self, text="Home")

        self.pos_btn = QPushButton(self, text="▲")

        self.inc_le = QLineEdit(self)
        self.inc_le.setAlignment(QtCore.Qt.AlignCenter)
        self.inc_le.setText("0")
        self.inc_le.setValidator(QDoubleValidator())
        self.inc_combo_box = QComboBox(self)
        self.inc_combo_box.addItems(cavro_units)
        # self.jog_check = QCheckBox(self, text="Jog")

        self.neg_btn = QPushButton(self, text="▼")

        self.move_abs_le = QLineEdit(self)
        self.move_abs_le.setAlignment(QtCore.Qt.AlignCenter)
        self.move_abs_le.setText("0")
        self.move_abs_le.setValidator(QDoubleValidator())
        self.move_abs_combo_box = QComboBox(self)
        self.move_abs_combo_box.addItems(cavro_units)
        self.move_abs_btn = QPushButton(self, text="Go")

        # length_scale_label = QLabel(self, text="Length scale: ")
        # self.length_scale_combo_box = QComboBox(self)
        #
        # self.length_scale_set_btn = QPushButton(self, text="Set")
        # self.settings_buttons.append(self.length_scale_set_btn)

        speed_label = QLabel(self, text="Speed: ")
        self.speed_le = DoubleLineEdit(self)
        self.speed_combo_box = QComboBox(self)
        self.speed_combo_box.addItems(cavro_units)
        self.speed_set_btn = QPushButton(self, text="Set")
        self.settings_buttons.append(self.speed_set_btn)

        valve_label = QLabel(self, text="Valve: ")
        self.valve_combo_box = QComboBox(self)
        self.valve_combo_box.addItems(["1", "2", "3", "4"])
        self.valve_set_btn = QPushButton(self, text="Go")
        self.settings_buttons.append(self.valve_set_btn)

        self.stop_btn = QPushButton(self, text="STOP")
        self.stop_btn.setStyleSheet('QPushButton {color: red;}')

        v_layout = QVBoxLayout(self)
        v_layout.addWidget(self.home_btn)

        v_layout.addWidget(self.pos_btn)
        le_jog_layout = QHBoxLayout()
        le_jog_layout.addWidget(self.inc_le)
        le_jog_layout.addWidget(self.inc_combo_box)
        # le_jog_layout.addWidget(self.jog_check)
        v_layout.addLayout(le_jog_layout)
        v_layout.addWidget(self.neg_btn)
        move_abs_layout = QHBoxLayout()
        move_abs_layout.addWidget(self.move_abs_le)
        move_abs_layout.addWidget(self.move_abs_combo_box)
        move_abs_layout.addWidget(self.move_abs_btn)
        v_layout.addLayout(move_abs_layout)

        # length_scale_layout = QHBoxLayout()
        # length_scale_layout.addWidget(length_scale_label)
        # length_scale_layout.addWidget(self.length_scale_combo_box)
        # length_scale_layout.addWidget(self.length_scale_set_btn)
        # v_layout.addLayout(length_scale_layout)

        speed_layout = QHBoxLayout()
        speed_layout.addWidget(speed_label)
        speed_layout.addWidget(self.speed_le)
        speed_layout.addWidget(self.speed_combo_box)
        speed_layout.addWidget(self.speed_set_btn)

        valve_layout = QHBoxLayout()
        valve_layout.addWidget(valve_label)
        valve_layout.addWidget(self.valve_combo_box)
        valve_layout.addWidget(self.valve_set_btn)


        v_layout.addLayout(speed_layout)
        v_layout.addLayout(valve_layout)
        v_layout.addWidget(self.stop_btn)

    # def is_jogging(self) -> bool:
    #     """ Returns the state of the jogging checkbox. """
    #     return self.jog_check.isChecked()
    #
    # def set_jogging(self, checked=True):
    #     """
    #     Sets the state of the jogging checkbox.
    #     """
    #     self.jog_check.setChecked(checked)
    #     # return self.jog_check.isChecked()
