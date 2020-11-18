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

    def export_for_save(self):
        """
        Return parameter configurations for save.
        """
        inc = {}
        inc_unit = {}
        abs = {}
        abs_unit = {}
        speed = {}
        speed_unit = {}
        valve = {}
        load_water_vol = {}
        load_water_unit = {}
        rinse_vol = {}
        rinse_unit = {}
        for i, c in enumerate(self.cavro_widgets):
            inc[i] = c.inc_le.text()
            inc_unit[i] = c.inc_combo_box.currentText()
            abs[i] = c.move_abs_le.text()
            abs_unit[i] = c.move_abs_combo_box.currentText()
            speed[i] = c.speed_le.text()
            speed_unit[i] = c.speed_combo_box.currentText()
            valve[i] = c.valve_combo_box.currentText()
            load_water_vol[i] = c.load_water_le.text()
            load_water_unit[i] = c.load_water_combo_box.currentText()
            rinse_vol[i] = c.rinse_le.text()
            rinse_unit[i] = c.rinse_combo_box.currentText()
        export_data = { "inc": inc,
                        "inc_unit": inc_unit,
                        "abs": abs,
                        "abs_unit": abs_unit,
                        "speed": speed,
                        "speed_unit": speed_unit,
                        "valve": valve,
                        "load_water_vol": load_water_vol,
                        "load_water_unit": load_water_unit,
                        "rinse_vol": rinse_vol,
                        "rinse_unit": rinse_unit,
                      }
        return export_data

    def import_data(self, d):
        """
        Load parameter configuration from dictionary
        """
        # return
        for ind, c in enumerate(self.cavro_widgets):
            i = str(ind)
            c.inc_le.setText(d["inc"][i])
            c.inc_combo_box.setCurrentText(d["inc_unit"][i])
            c.move_abs_le.setText(d["abs"][i])
            c.move_abs_combo_box.setCurrentText(d["abs_unit"][i])
            c.speed_le.setText(d["speed"][i])
            c.speed_combo_box.setCurrentText(d["speed_unit"][i])
            c.valve_combo_box.setCurrentText(d["valve"][i])
            c.load_water_le.setText(d["load_water_vol"][i])
            c.load_water_combo_box.setCurrentText(d["load_water_unit"][i])
            c.rinse_le.setText(d["rinse_vol"][i])
            c.rinse_combo_box.setCurrentText(d["rinse_unit"][i])

    def set_all(self):
        for c in self.cavro_widgets:
            for button in c.settings_buttons:
                button.click()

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

        self.inc_le = DoubleLineEdit(self)
        self.inc_combo_box = QComboBox(self)
        self.inc_combo_box.addItems(cavro_units)

        self.neg_btn = QPushButton(self, text="▼")

        self.move_abs_le = DoubleLineEdit(self)
        self.move_abs_combo_box = QComboBox(self)
        self.move_abs_combo_box.addItems(cavro_units)
        self.move_abs_btn = QPushButton(self, text="Go")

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
        # self.settings_buttons.append(self.valve_set_btn)

        self.stop_btn = QPushButton(self, text="STOP")
        self.stop_btn.setStyleSheet('QPushButton {color: red;}')

        self.load_water_le = DoubleLineEdit(self)
        self.load_water_btn = QPushButton(self, text="Load water")
        self.load_water_combo_box = QComboBox(self)
        self.load_water_combo_box.addItems(cavro_units)

        self.purge_btn = QPushButton(self, text="Purge to waste")

        self.rinse_le = DoubleLineEdit(self)
        self.rinse_btn = QPushButton(self, text="Rinse")
        self.rinse_combo_box = QComboBox(self)
        self.rinse_combo_box.addItems(cavro_units)

        v_layout = QVBoxLayout(self)
        v_layout.addWidget(self.home_btn)

        v_layout.addWidget(self.pos_btn)
        le_jog_layout = QHBoxLayout()
        le_jog_layout.addWidget(self.inc_le)
        le_jog_layout.addWidget(self.inc_combo_box)

        v_layout.addLayout(le_jog_layout)
        v_layout.addWidget(self.neg_btn)
        move_abs_layout = QHBoxLayout()
        move_abs_layout.addWidget(self.move_abs_le)
        move_abs_layout.addWidget(self.move_abs_combo_box)
        move_abs_layout.addWidget(self.move_abs_btn)
        v_layout.addLayout(move_abs_layout)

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

        load_water_layout = QHBoxLayout()
        load_water_layout.addWidget(self.load_water_le)
        load_water_layout.addWidget(self.load_water_combo_box)
        load_water_layout.addWidget(self.load_water_btn)

        v_layout.addLayout(load_water_layout)

        v_layout.addWidget(self.purge_btn)

        rinse_layout = QHBoxLayout()
        rinse_layout.addWidget(self.rinse_le)
        rinse_layout.addWidget(self.rinse_combo_box)
        rinse_layout.addWidget(self.rinse_btn)

        v_layout.addLayout(rinse_layout)

        v_layout.addWidget(self.stop_btn)
