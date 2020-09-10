from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from .line_edits import DoubleLineEdit
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore
from tools.dicts_lists import zaber_length_units, zaber_ang_position_units, zaber_axis_coordinate_map
from zaber_motion.ascii import AxisType

class MotorWidget(QWidget):
    """
    Widget to control the motors.
    Want to be able to control the motor speed, location, direction.
    """
    def __init__(self, master, motor_types, num_motors=0, **kwargs):
        """
        Creates the main motor widget, with one MotorControlWidget for each detected zaber stage.
        So far, only works with linear stages.
        Will need to append with some angular stage stuff.
        Maybe make a dictionary of the known angular stages we have, so we can relate their device names to their type.
        """
        QWidget.__init__(self, master, **kwargs)
        self.motor_widgets = []
        self.layout = QVBoxLayout(self)
        motor_layout = QHBoxLayout()
        for i in range(num_motors):
            m_ctrl = MotorControlWidget(self, motor_types[i], id=i)
            motor_layout.addWidget(m_ctrl)
            self.motor_widgets.append(m_ctrl)
        self.set_all_btn = QPushButton(self, text="Set all")
        self.move_abs_all_btn = QPushButton(self, text="Go all")
        self.stop_all_btn = QPushButton(self, text="STOP ALL")
        self.stop_all_btn.setStyleSheet('QPushButton {color: red;}')
        self.home_all_btn = QPushButton(self, text="Home all")

        global_button_layout = QHBoxLayout()
        global_button_layout.addWidget(self.set_all_btn)
        global_button_layout.addWidget(self.move_abs_all_btn)
        global_button_layout.addWidget(self.stop_all_btn)
        global_button_layout.addWidget(self.home_all_btn)

        self.layout.addLayout(motor_layout)
        self.layout.addLayout(global_button_layout)

    def display_motor_positions(self, positions):
        """
        Update method for the position_display labels.
        """
        for i, m in enumerate(self.motor_widgets):
            m.position_display.setText(str(positions[i]))

    def display_motor_units(self, units):
        """
        Update method for the unit_display labels.
        """
        for i, m in enumerate(self.motor_widgets):
            m.unit_display.setText(str(units[i]))

    def display_motor_speeds(self, speeds):
        """
        Update method for the speed_display labels.
        """
        for i, m in enumerate(self.motor_widgets):
            m.speed_display.setText(str(speeds[i]))

    def display_motor_busy(self, busy_state_list):
        """
        Update method for the speed_display labels.
        """
        for i, m in enumerate(self.motor_widgets):
            m.busy_display.setText(str(busy_state_list[i]))

    def set_axis_names(self, names):
        """
        Update method for the name labels.
        """
        for id, axis in enumerate(self.motor_widgets):
            axis.id_label.setText(str(id+1)+": "+names[id])

    def set_axis_types(self, types):
        for id, axis in enumerate(self.motor_widgets):
            axis.type_display.setText(str(types[id]))

    def set_axis_coordinates(self):
        try:
            for id, axis in enumerate(self.motor_widgets):
                axis.coordinate_display.setText(zaber_axis_coordinate_map[str(id)])
        except:
            print("Axis coordinate mismatch. Check if axis assembly is consistent with zaber_axis_coordinate_map.")

    def set_all(self):
        """
        Triggers all settings buttons on the widget. Useful for batch setting after load.
        """
        for w in self.motor_widgets:
            for button in w.settings_buttons:
                button.click()

    def export_for_save(self):
        """
        Return parameter configurations for save.
        """
        inc = {}
        abs = {}
        jog = {}
        unit = {}
        speed = {}

        for i, m in enumerate(self.motor_widgets):
            inc[i] = m.inc_le.text()
            abs[i] = m.move_abs_le.text()
            jog[i] = m.is_jogging()
            unit[i] = m.length_scale_combo_box.currentText()
            speed[i] = m.speed_le.text()

        export_data = { "inc": inc,
                        "abs": abs,
                        "length_scale_unit": unit,
                        "jog": jog,
                        "speed": speed
                      }
        return export_data

    def import_data(self, d):
        """
        Load parameter configuration from dictionary.
        """
        for ind, m in enumerate(self.motor_widgets):
            i = str(ind)
            m.inc_le.setText(d["inc"][i])
            m.move_abs_le.setText(d["abs"][i])
            m.length_scale_combo_box.setCurrentText(d["length_scale_unit"][i])
            m.set_jogging(d["jog"][i])
            m.speed_le.setText(d["speed"][i])
        # print(imported_data)

class MotorControlWidget(QWidget):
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
    def __init__(self, master, motor_type, id=0, **kwargs) -> None:
        """
        Initializing the widget, and calling the inherited constructor.

        Parameters:
            master - Parent to this widget, should be a Qwidget.
            motor_type - Type of motor, int (1 = LINEAR, 2 = ROTARY)
        """
        QWidget.__init__(self, master, **kwargs)
        self.settings_buttons = []
        self.id = id
        self.id_label = QLabel(self, text="Axis {}".format(self.id))

        coordinate_label = QLabel(self, text="Axis coordinate: ")
        self.coordinate_display = QLabel(self, text="")

        type_label = QLabel(self, text="Axis type: ")
        self.type_display = QLabel(self, text="")

        position_label = QLabel(self, text="Position: ")
        self.position_display = QLabel(self, text="")

        speed_display_label = QLabel(self, text="Speed: ")
        self.speed_display = QLabel(self, text="")

        unit_label = QLabel(self, text="Length scale: ")
        self.unit_display = QLabel(self, text="")

        busy_label = QLabel(self, text="Busy: ")
        self.busy_display = QLabel(self, text="")


        self.home_btn = QPushButton(self, text="Home")

        self.pos_btn = QPushButton(self, text="▲")

        self.inc_le = QLineEdit(self)
        self.inc_le.setAlignment(QtCore.Qt.AlignCenter)
        self.inc_le.setText("0")
        self.inc_le.setValidator(QDoubleValidator())
        self.jog_check = QCheckBox(self, text="Jog")

        self.neg_btn = QPushButton(self, text="▼")

        self.move_abs_le = QLineEdit(self)
        self.move_abs_le.setAlignment(QtCore.Qt.AlignCenter)
        self.move_abs_le.setText("0")
        self.move_abs_le.setValidator(QDoubleValidator())
        self.move_abs_btn = QPushButton(self, text="Go")

        length_scale_label = QLabel(self, text="Length scale: ")
        self.length_scale_combo_box = QComboBox(self)
        if motor_type == AxisType.LINEAR:
            self.length_scale_combo_box.addItems(zaber_length_units.keys())
        elif motor_type == AxisType.ROTARY:
            self.length_scale_combo_box.addItems(zaber_ang_position_units.keys())

        self.length_scale_set_btn = QPushButton(self, text="Set")
        self.settings_buttons.append(self.length_scale_set_btn)

        speed_label = QLabel(self, text="Speed: ")
        self.speed_le = DoubleLineEdit(self)
        self.speed_set_btn = QPushButton(self, text="Set")
        self.settings_buttons.append(self.speed_set_btn)

        self.stop_btn = QPushButton(self, text="STOP")
        self.stop_btn.setStyleSheet('QPushButton {color: red;}')

        v_layout = QVBoxLayout(self)
        v_layout.addWidget(self.id_label)

        coordinate_layout = QHBoxLayout()
        coordinate_layout.addWidget(coordinate_label)
        coordinate_layout.addWidget(self.coordinate_display)
        v_layout.addLayout(coordinate_layout)

        type_layout = QHBoxLayout()
        type_layout.addWidget(type_label)
        type_layout.addWidget(self.type_display)
        v_layout.addLayout(type_layout)

        position_layout = QHBoxLayout()
        position_layout.addWidget(position_label)
        position_layout.addWidget(self.position_display)
        v_layout.addLayout(position_layout)

        speed_display_layout = QHBoxLayout()
        speed_display_layout.addWidget(speed_display_label)
        speed_display_layout.addWidget(self.speed_display)
        v_layout.addLayout(speed_display_layout)

        unit_layout = QHBoxLayout()
        unit_layout.addWidget(unit_label)
        unit_layout.addWidget(self.unit_display)
        v_layout.addLayout(unit_layout)

        busy_layout = QHBoxLayout()
        busy_layout.addWidget(busy_label)
        busy_layout.addWidget(self.busy_display)
        v_layout.addLayout(busy_layout)

        v_layout.addWidget(self.home_btn)

        v_layout.addWidget(self.pos_btn)
        le_jog_layout = QHBoxLayout()
        le_jog_layout.addWidget(self.inc_le)
        le_jog_layout.addWidget(self.jog_check)
        v_layout.addLayout(le_jog_layout)
        v_layout.addWidget(self.neg_btn)
        move_abs_layout = QHBoxLayout()
        move_abs_layout.addWidget(self.move_abs_le)
        move_abs_layout.addWidget(self.move_abs_btn)
        v_layout.addLayout(move_abs_layout)

        length_scale_layout = QHBoxLayout()
        length_scale_layout.addWidget(length_scale_label)
        length_scale_layout.addWidget(self.length_scale_combo_box)
        length_scale_layout.addWidget(self.length_scale_set_btn)
        v_layout.addLayout(length_scale_layout)

        speed_layout = QHBoxLayout()
        speed_layout.addWidget(speed_label)
        speed_layout.addWidget(self.speed_le)
        speed_layout.addWidget(self.speed_set_btn)

        v_layout.addLayout(speed_layout)
        v_layout.addWidget(self.stop_btn)

    def is_jogging(self) -> bool:
        """ Returns the state of the jogging checkbox. """
        return self.jog_check.isChecked()

    def set_jogging(self, checked=True):
        """
        Sets the state of the jogging checkbox.
        """
        self.jog_check.setChecked(checked)
        # return self.jog_check.isChecked()
