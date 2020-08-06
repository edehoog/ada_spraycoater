from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore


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
        master - Parent to this widget, should be a tk widget.
        id - the ID connected to the motor. Used as an index when looking for
             a specific axis.
        validate_command - Function used to validate tk.Entry instances.
        pos_btn - tk.Button for moving in the positive direction.
        inc_ent - tk.Entry to set increment amounts.
        jog_check - CheckButton for toggling jogging.
        neg_btn - tk.Button for moving in the negative direction.
        move_abs_ent - tk.Entry to set position to move to.
        move_abs_btn - tk.Button to trigger the absolute move.
        stop_btn - tk.Button to trigger an axis to stop.
    """
    def __init__(self, master, id=0, **kwargs) -> None:
        """
        Initializing the widget, and calling the inherited constructor.

        Parameters:
            master - Parent to this widget, should be a tk widget.
        """
        QWidget.__init__(self, master, **kwargs)
        self.id = id
        self.id_label = QLabel(self, text="Axis {}".format(self.id))

        self.position_label = QLabel(self, text="")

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

        self.stop_btn = QPushButton(self, text="STOP")
        self.stop_btn.setStyleSheet('QPushButton {color: red;}')

        v_layout = QVBoxLayout(self)
        v_layout.addWidget(self.id_label)
        v_layout.addWidget(self.position_label)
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
        v_layout.addWidget(self.stop_btn)

    def is_jogging(self) -> bool:
        """ Returns the state of the jogging checkbox. """
        return self.jog_check.isChecked()
