from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QFrame
from .line_edits import DoubleLineEdit, PlusMinusLineEdit, GoLineEdit
from src.spraycoater.tools.dicts_lists import cavro_units, zaber_length_units
from .multiline_setup_widget import MultiLineSetupWidget
from .controller_widget import ControllerWidget
from src.spraycoater.spraycoater_controller.spraycoater_points import spraycoater_points
from src.spraycoater.spraycoater_controller.point import NozzlePoint
from functools import partial
import logging
import threading

logger = logging.getLogger(__name__)

class QHLine(QFrame):
    def __init__(self):
        super(QHLine, self).__init__()
        self.setFrameShape(QFrame.HLine)
        self.setFrameShadow(QFrame.Sunken)

class FilmingWidget(QWidget):
    """
    This should house the sequences that require more than one controller.
    """
    def __init__(self, master, spraycoater_controller):
        self.sc = spraycoater_controller
        QWidget.__init__(self, master)
        self.layout = QVBoxLayout(self)
        self.layouts = []

        # Home buttons
        home_all_btn = QPushButton(self, text="Home everything")
        home_all_btn.clicked.connect(self.home_everything)
        home_motors_btn = QPushButton(self, text="Home motors")
        home_motors_btn.clicked.connect(self.home_motors)
        home_cavro_btn = QPushButton(self, text="Home Cavros")
        home_cavro_btn.clicked.connect(self.home_cavro)
        self.createLayout([home_all_btn, home_motors_btn, home_cavro_btn])

        # Move by
        x_move_by = PlusMinusLineEdit(self, "X")
        x_move_by.plus_button.clicked.connect(partial(self.move_by, "X", "+", x_move_by))
        x_move_by.minus_button.clicked.connect(partial(self.move_by, "X", "-", x_move_by))
        y_move_by = PlusMinusLineEdit(self, "Y")
        y_move_by.plus_button.clicked.connect(partial(self.move_by, "Y", "+", y_move_by))
        y_move_by.minus_button.clicked.connect(partial(self.move_by, "Y", "-", y_move_by))
        z_move_by = PlusMinusLineEdit(self, "Z")
        z_move_by.plus_button.clicked.connect(partial(self.move_by, "Z", "+", z_move_by))
        z_move_by.minus_button.clicked.connect(partial(self.move_by, "Z", "-", z_move_by))
        self.createLayout([x_move_by, y_move_by, z_move_by])

        # Move to
        x_move_to = GoLineEdit(self, "X")
        x_move_to.go_button.clicked.connect(partial(self.move_to, "X", x_move_to))
        y_move_to = GoLineEdit(self, "Y")
        y_move_to.go_button.clicked.connect(partial(self.move_to, "Y", y_move_to))
        z_move_to = GoLineEdit(self, "Z")
        z_move_to.go_button.clicked.connect(partial(self.move_to, "Z", z_move_to))
        self.createLayout([x_move_to, y_move_to, z_move_to])

        location_label = QLabel(self, text="Key locations: ")
        location_combo_box = QComboBox(self)
        location_go_button = QPushButton(self, text="Go")
        locations = {}
        locations["home"] = spraycoater_points["home"]
        locations["vial_platform"] = spraycoater_points["vial_platform"]
        locations["waste_beaker"] = spraycoater_points["waste_beaker"]
        locations["manual_vial"] = spraycoater_points["manual_vials"][0]
        locations["slide_corner"] = spraycoater_points["slide_corners"][1]
        locations["slide_center"] = spraycoater_points["slide_locations"][1]
        locations["bath"] = spraycoater_points["ultrasonic_bath_needle_dip"]
        location_combo_box.addItems(list(locations.keys()))
        self.createLayout([location_label, location_combo_box, location_go_button])
        location_go_button.clicked.connect(partial(self.move_to_named, location_combo_box, locations))

        draw_label = QLabel(self, text="Draw from: ")
        draw_combo_box = QComboBox(self)
        draw_locations = {}
        draw_locations["here"] = None
        draw_locations["vial_platform"] = spraycoater_points["vial_platform"]
        draw_locations["manual_vial"] = spraycoater_points["manual_vials"][0]
        draw_combo_box.addItems(list(draw_locations.keys()))
        draw_amount_label = QLabel("Amount in mL: ")
        draw_amount_le = DoubleLineEdit(self)
        draw_amount_le.setText("0.1")
        draw_button = QPushButton(self, text="Draw")
        self.createLayout([draw_label, draw_combo_box, draw_amount_label, draw_amount_le, draw_button])
        draw_button.clicked.connect(partial(self.draw_sample, draw_combo_box, draw_locations, draw_amount_le))

        spray_amount_label = QLabel(self, text="Amount to spray in mL: ")
        spray_amount_le = DoubleLineEdit(self)
        spray_amount_le.setText("0.1")
        spray_flowrate_label = QLabel(self, text="Spray speed in mL/s: ")
        spray_flowrate_le = DoubleLineEdit(self)
        spray_flowrate_le.setText("0.5")
        spray_btn = QPushButton(self, text="Spray here")
        self.createLayout([spray_amount_label, spray_amount_le, spray_flowrate_label, spray_flowrate_le, spray_btn])








        for l in self.layouts:
            self.layout.addLayout(l)

    def draw_sample(self, location_combo_box, locations, amount_le):
        key = location_combo_box.currentText()
        if key == "here":
            point = self.sc.nozzle.get_current_point()
        else:
            point = locations[key]
        amount_in_ml = float(amount_le.text())
        thread = threading.Thread(target=self.sc.draw_from_container,
                                  kwargs={"container_point": point,
                                          "draw_volume": {"value": amount_in_ml,
                                                          "unit": "mL"},
                                          "wait_time": 2
                                         })
        thread.start()

    def move_to_named(self, location_combo_box, locations):
        key = location_combo_box.currentText()
        point = locations[key]
        thread = threading.Thread(target=self.sc.nozzle.move_to, kwargs={"point": point})
        thread.start()
        # self.sc.nozzle.move_to(point=point)

    def move_to(self, axis, go_le):
        point = self.sc.nozzle.get_current_point()
        value = float(go_le.le.text())
        point.p[axis.lower()] = value
        # point = NozzlePoint({axis.lower(): value})
        thread = threading.Thread(target=self.sc.nozzle.move_to, kwargs={"point": point})
        thread.start()
        # self.sc.nozzle.move_to(point=point)

    def move_by(self, axis, direction, pm_le):
        value = float(pm_le.le.text())
        if direction == "-":
            value = -value
        point = NozzlePoint({axis.lower(): value})
        thread = threading.Thread(target=self.sc.nozzle.move_to, kwargs={"point": point})
        thread.start()
        # self.sc.nozzle.move_by(point=point)

    def home_everything(self):
        self.home_motors()
        self.home_cavro()

    def home_motors(self):
        thread = threading.Thread(target=self.sc.nozzle.home,
                                  kwargs={"wait_until_idle": True})
        thread.start()
        # self.sc.nozzle.home()

    def home_cavro(self):
        thread = threading.Thread(target=self.sc.cavro.home, args=(0,))
        thread.start()
        # self.sc.cavro.home(0)

    def createLayout(self, widgets):
        new_layout = QHBoxLayout()
        for w in widgets:
            new_layout.addWidget(w)
        self.layouts.append(new_layout)

    # def export_for_save(self):
    #     draw_nozzle = {}
    #     spray = {}
    #     dispense = {}
    #     multi_line = {}
    #
    #     draw_nozzle["val"] = self.draw_nozzle_le.text()
    #     draw_nozzle["unit"] = self.draw_nozzle_combo_box.currentText()
    #     spray["val"] = self.mist_le.text()
    #     spray["unit"] = self.mist_combo_box.currentText()
    #     dispense["x"] = self.dispense_and_move_x_le.text()
    #     dispense["y"] = self.dispense_and_move_y_le.text()
    #     dispense["time"] = self.dispense_and_move_t_le.text()
    #     dispense["rate"] = self.dispense_and_move_r_le.text()
    #
    #     mlw = self.multi_line_widget
    #     multi_line["x_travel"] = {"val": mlw.spray_length_x_le.text(),
    #                               "unit": mlw.spray_length_x_combo_box.currentText()}
    #     multi_line["y_travel"] = {"val": mlw.spray_length_y_le.text(),
    #                               "unit": mlw.spray_length_y_combo_box.currentText()}
    #     multi_line["spray_time"] = mlw.spray_time_le.text()
    #     multi_line["spray_rate"] = {"val": mlw.spray_rate_le.text(),
    #                                 "unit": mlw.spray_rate_combo_box.currentText()}
    #     multi_line["x_inc"] = {"val": mlw.x_inc_le.text(),
    #                            "unit": mlw.x_inc_combo_box.currentText()}
    #     multi_line["y_inc"] = {"val": mlw.y_inc_le.text(),
    #                            "unit": mlw.y_inc_combo_box.currentText()}
    #     multi_line["z_height"] = {"val": mlw.z_height_le.text(),
    #                               "unit": mlw.z_height_combo_box.currentText()}
    #     multi_line["z2_height"] = {"val": mlw.z2_height_le.text(),
    #                                "unit": mlw.z2_height_combo_box.currentText()}
    #     multi_line["num_lines"] = mlw.num_lines_le.text()
    #
    #     export_data = { "draw_nozzle": draw_nozzle,
    #                     "spray": spray,
    #                     "dispense": dispense,
    #                     "multi_line": multi_line
    #                     }
    #     return export_data
    #
    # def import_data(self, d):
    #     self.draw_nozzle_le.setText(d["draw_nozzle"]["val"])
    #     self.draw_nozzle_combo_box.setCurrentText(d["draw_nozzle"]["unit"])
    #     self.mist_le.setText(d["spray"]["val"])
    #     self.mist_combo_box.setCurrentText(d["spray"]["unit"])
    #     self.dispense_and_move_x_le.setText(d["dispense"]["x"])
    #     self.dispense_and_move_y_le.setText(d["dispense"]["y"])
    #     self.dispense_and_move_t_le.setText(d["dispense"]["time"])
    #     self.dispense_and_move_r_le.setText(d["dispense"]["rate"])
    #     mlw = self.multi_line_widget
    #     data = d["multi_line"]
    #     mlw.spray_length_x_le.setText(data["x_travel"]["val"])
    #     mlw.spray_length_x_combo_box.setCurrentText(data["x_travel"]["unit"])
    #     mlw.spray_length_y_le.setText(data["y_travel"]["val"])
    #     mlw.spray_length_y_combo_box.setCurrentText(data["y_travel"]["unit"])
    #     mlw.spray_time_le.setText(data["spray_time"])
    #     mlw.spray_rate_le.setText(data["spray_rate"]["val"])
    #     mlw.spray_rate_combo_box.setCurrentText(data["spray_rate"]["unit"])
    #     mlw.x_inc_le.setText(data["x_inc"]["val"])
    #     mlw.x_inc_combo_box.setCurrentText(data["x_inc"]["unit"])
    #     mlw.y_inc_le.setText(data["y_inc"]["val"])
    #     mlw.y_inc_combo_box.setCurrentText(data["y_inc"]["unit"])
    #     mlw.z_height_le.setText(data["z_height"]["val"])
    #     mlw.z_height_combo_box.setCurrentText(data["z_height"]["unit"])
    #     mlw.z2_height_le.setText(data["z2_height"]["val"])
    #     mlw.z2_height_combo_box.setCurrentText(data["z2_height"]["unit"])
    #     mlw.num_lines_le.setText(data["num_lines"])
