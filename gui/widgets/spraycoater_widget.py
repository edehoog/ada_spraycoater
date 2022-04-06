from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QFrame
from .line_edits import DoubleLineEdit
from src.spraycoater.tools.dicts_lists import cavro_units, zaber_length_units
from .multiline_setup_widget import MultiLineSetupWidget
from .controller_widget import ControllerWidget

# from PyQt5.QtGui import QFrame


class QHLine(QFrame):
    def __init__(self):
        super(QHLine, self).__init__()
        self.setFrameShape(QFrame.HLine)
        self.setFrameShadow(QFrame.Sunken)


class SpraycoaterWidget(QWidget):
    """
    This should house the sequences that require more than one controller.
    """
    def __init__(self, master):
        QWidget.__init__(self, master)
        self.layout = QVBoxLayout(self)
        self.layouts = []

        self.controller_btn = QPushButton(self, text="Controller mode")
        self.controller_widget = ControllerWidget(self)
        self.createLayout([self.controller_btn])

        self.draw_nozzle_le = DoubleLineEdit(self)
        self.draw_nozzle_btn = QPushButton(self, text="Draw from nozzle")
        self.draw_nozzle_combo_box = QComboBox(self)
        self.draw_nozzle_combo_box.addItems(cavro_units)
        self.createLayout([self.draw_nozzle_le, self.draw_nozzle_combo_box, self.draw_nozzle_btn])

        self.mist_volume_le = DoubleLineEdit(self)
        self.mist_power_le = DoubleLineEdit(self)
        mist_power_label = QLabel(self, text="power (%)")
        self.mist_flowrate_le = DoubleLineEdit(self)
        mist_flowrate_label = QLabel(self, text="mL/s")
        self.mist_btn = QPushButton(self, text="Spray mist")
        self.mist_volume_combo_box = QComboBox(self)
        self.mist_volume_combo_box.addItems(cavro_units)
        self.mist_airflow_combo_box = QComboBox(self)
        self.mist_airflow_combo_box.addItems(["Air Off", "Air On"]) # add Air on and Air off
        self.createLayout([self.mist_volume_le, self.mist_volume_combo_box, self.mist_flowrate_le, mist_flowrate_label, self.mist_power_le, mist_power_label, self.mist_airflow_combo_box, self.mist_btn])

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

        self.multi_line_btn = QPushButton(self, text="Mutli-line setup")
        self.multi_line_widget = MultiLineSetupWidget(self)
        self.createLayout([self.multi_line_btn])

        # set hotplate temperature
        set_temp_label = QLabel(self, text="degrees C")
        self.set_temp_le = DoubleLineEdit(self)
        self.set_temp_btn = QPushButton(self, text="Set Temperature")
        self.createLayout([set_temp_label,
                           self.set_temp_le,
                           self.set_temp_btn])

        for l in self.layouts:
            self.layout.addLayout(l)

    def createLayout(self, widgets):
        new_layout = QHBoxLayout()
        for w in widgets:
            new_layout.addWidget(w)
        self.layouts.append(new_layout)

    def export_for_save(self):
        draw_nozzle = {}
        spray = {}
        dispense = {}
        multi_line = {}

        draw_nozzle["val"] = self.draw_nozzle_le.text()
        draw_nozzle["unit"] = self.draw_nozzle_combo_box.currentText()
        spray["val"] = self.mist_le.text()
        spray["unit"] = self.mist_combo_box.currentText()
        dispense["x"] = self.dispense_and_move_x_le.text()
        dispense["y"] = self.dispense_and_move_y_le.text()
        dispense["time"] = self.dispense_and_move_t_le.text()
        dispense["rate"] = self.dispense_and_move_r_le.text()

        mlw = self.multi_line_widget
        multi_line["x_travel"] = {"val": mlw.spray_length_x_le.text(),
                                  "unit": mlw.spray_length_x_combo_box.currentText()}
        multi_line["y_travel"] = {"val": mlw.spray_length_y_le.text(),
                                  "unit": mlw.spray_length_y_combo_box.currentText()}
        multi_line["spray_time"] = mlw.spray_time_le.text()
        multi_line["spray_rate"] = {"val": mlw.spray_rate_le.text(),
                                    "unit": mlw.spray_rate_combo_box.currentText()}
        multi_line["x_inc"] = {"val": mlw.x_inc_le.text(),
                               "unit": mlw.x_inc_combo_box.currentText()}
        multi_line["y_inc"] = {"val": mlw.y_inc_le.text(),
                               "unit": mlw.y_inc_combo_box.currentText()}
        multi_line["z_height"] = {"val": mlw.z_height_le.text(),
                               "unit": mlw.z_height_combo_box.currentText()}
        multi_line["z2_height"] = {"val": mlw.z2_height_le.text(),
                               "unit": mlw.z2_height_combo_box.currentText()}
        multi_line["num_lines"] = mlw.num_lines_le.text()

        export_data = { "draw_nozzle": draw_nozzle,
                        "spray": spray,
                        "dispense": dispense,
                        "multi_line": multi_line
                      }
        return export_data

    def import_data(self, d):
        self.draw_nozzle_le.setText(d["draw_nozzle"]["val"])
        self.draw_nozzle_combo_box.setCurrentText(d["draw_nozzle"]["unit"])
        self.mist_le.setText(d["spray"]["val"])
        self.mist_combo_box.setCurrentText(d["spray"]["unit"])
        self.dispense_and_move_x_le.setText(d["dispense"]["x"])
        self.dispense_and_move_y_le.setText(d["dispense"]["y"])
        self.dispense_and_move_t_le.setText(d["dispense"]["time"])
        self.dispense_and_move_r_le.setText(d["dispense"]["rate"])
        mlw = self.multi_line_widget
        data = d["multi_line"]
        mlw.spray_length_x_le.setText(data["x_travel"]["val"])
        mlw.spray_length_x_combo_box.setCurrentText(data["x_travel"]["unit"])
        mlw.spray_length_y_le.setText(data["y_travel"]["val"])
        mlw.spray_length_y_combo_box.setCurrentText(data["y_travel"]["unit"])
        mlw.spray_time_le.setText(data["spray_time"])
        mlw.spray_rate_le.setText(data["spray_rate"]["val"])
        mlw.spray_rate_combo_box.setCurrentText(data["spray_rate"]["unit"])
        mlw.x_inc_le.setText(data["x_inc"]["val"])
        mlw.x_inc_combo_box.setCurrentText(data["x_inc"]["unit"])
        mlw.y_inc_le.setText(data["y_inc"]["val"])
        mlw.y_inc_combo_box.setCurrentText(data["y_inc"]["unit"])
        mlw.z_height_le.setText(data["z_height"]["val"])
        mlw.z_height_combo_box.setCurrentText(data["z_height"]["unit"])
        mlw.z2_height_le.setText(data["z2_height"]["val"])
        mlw.z2_height_combo_box.setCurrentText(data["z2_height"]["unit"])
        mlw.num_lines_le.setText(data["num_lines"])
