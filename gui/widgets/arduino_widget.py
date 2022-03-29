from .line_edits import DoubleLineEdit
from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox, QRadioButton
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore

class ArduinoWidget(QWidget):
    def __init__(self, master, num_relays=0, **kwargs) -> None:
        """
        Constructor for the ArduinoWidget.
        The sizing is arbitrary, just so it doesn't look too spread out, and has no effect on functionality.
        Creates a list of relays, as well as the set_all button.
        """
        QWidget.__init__(self, master, **kwargs)

        self.relays = []
        self.pwms = []
        vbox = QVBoxLayout(self)
        hbox = QHBoxLayout()

        for i in range(num_relays):
            relay = RelayWidget(self, i)
            hbox.addWidget(relay)
            self.relays.append(relay)

        phbox = QHBoxLayout()

        num_pwm = 3
        for i in range(num_pwm):
            pwm = PWMWidget(self, i)
            phbox.addWidget(pwm)
            self.pwms.append(pwm)

        self.set_all_btn = QPushButton(self, text="Set all")
        vbox.addLayout(hbox)
        vbox.addLayout(phbox)
        vbox.addWidget(self.set_all_btn)

    def export_for_save(self):
        """
        Return parameter configurations for save.
        """
        relay_states = {}
        for i, relay in enumerate(self.relays):
            relay_states[i] = relay.get_checked_radio_button().text()
        pwm_states = {}
        for i, pwm in enumerate(self.pwms):
            pwm_states[i] = pwm.get_val()
        export_data = {"relay_states": relay_states,
                       "pwm_states": pwm_states}
        return export_data

    def import_data(self, d):
        """
        Load parameter configurations from dictionary.
        """
        for i, relay in enumerate(self.relays):
            str_i = str(i)
            state = d["relay_states"][str_i].lower()
            relay.radio_btns[state].setChecked(True)
        for i, pwm in enumerate(self.pwms):
            str_i = str(i)
            state = d["pwm_states"][str_i]
            pwm.set_text(state)

class PWMWidget(QWidget):
    def __init__(self, master, id, **kwargs):
        QWidget.__init__(self, master, **kwargs)
        id_label = ['Nozzle Air \n(% of max)']
        self.id = id
        if id == 1:
            self.label = QLabel(self, text="{}: ".format(id_label[0]))
        else:
            self.label = QLabel(self, text="PWM{}: ".format(self.id))
        self.set_push_btn = QPushButton(self, text="Set")
        self.pwm_le = DoubleLineEdit(self)

        h_box = QHBoxLayout(self)
        h_box.addWidget(self.label)
        h_box.addWidget(self.set_push_btn)
        h_box.addWidget(self.pwm_le)

    def get_val(self):
        return self.pwm_le.text()

    def set_text(self, text):
        self.pwm_le.setText(text)

class RelayWidget(QWidget):
    """
    Controls a single relay. Should come with 2 radio buttons, and a push button to set the value.
    """
    def __init__(self, master, id, **kwargs):
        """
        Initialise the status label, radio buttons, and push button.
        """
        QWidget.__init__(self, master, **kwargs)
        new_id = ['Nozzle Air', 'Needle', 'Sonicator','Air Blade']  # corresponding to relay 0 to 3, respectively
        self.id = id
        if id <= 3:
            self.label = QLabel(self, text="{}".format(new_id[id]))
        else:
            self.label = QLabel(self, text="Relay {}".format(self.id))
        s_label = QLabel(self, text="Status: ")
        self.status_label = QLabel(self, text="")
        label_box = QHBoxLayout()
        label_box.addWidget(s_label)
        label_box.addWidget(self.status_label)
        self.radio_btns = {}

        self.radio_btns["high"] = QRadioButton(self, text="High")
        self.radio_btns["high"].toggled.connect(self.update_checked)
        self.radio_btns["high"].setChecked(True)

        self.radio_btns["low"] = QRadioButton(self, text="Low")
        self.radio_btns["low"].toggled.connect(self.update_checked)

        self.set_push_btn = QPushButton(self, text="Set")


        vbox = QVBoxLayout(self)
        vbox.addWidget(self.label)
        vbox.addLayout(label_box)

        vbox.addWidget(self.radio_btns["high"])
        vbox.addWidget(self.radio_btns["low"])
        vbox.addWidget(self.set_push_btn)

        self.update_status_label()

    def update_checked(self, value):
        """
        Do something on radio button toggle. Unused for now, may prove useful in the future.
        """
        radio_button = self.sender()
        if radio_button.isChecked():
            pass

    def get_checked_radio_button(self):
        """
        Return the checked radio button.
        """
        for btn in self.radio_btns.values():
            if btn.isChecked():
                return btn

    def update_status_label(self):
        """
        Update the status label with the text of the checked radio button.
        """
        self.status_label.setText(self.get_checked_radio_button().text())
