import json
import tkinter as tk
from PyQt5.QtWidgets import QFileDialog

def save_values(widgets, master) -> None:
    """ Open a dialog and save the current configuration to a JSON file. """
    print("Save locations")
    save_file_name = QFileDialog.getSaveFileName(master, caption="Save As", filter="JSON file (*.json);;All files (*.*)")
    if save_file_name[0] is not "":
        motor_inc_vals = {}
        move_abs_vals = {}
        for m in widgets["motors"]:
            motor_inc_vals[m.id] = m.inc_le.text()
            move_abs_vals[m.id] = m.move_abs_le.text()
        speed_vals = {}
        for id, speed_widget in enumerate(widgets["motor_speeds"]):
            speed_vals[id] = speed_widget.get()
        unit_option_val = widgets["length_unit_combo_box"].currentText()

        all_data = {"motor_inc_vals": motor_inc_vals,
                    "move_abs_vals": move_abs_vals,
                    "unit_option_val": unit_option_val,
                    "speed_vals": speed_vals
                   }
        with open(save_file_name[0], 'w') as f:
            json.dump(all_data, f, indent=4)

def load_values(widgets, master) -> None:
    """ Load saved values from a JSON into the current configuration. """
    print("Import saved locations")
    file_path = QFileDialog.getOpenFileName(master, caption="Open", filter="JSON file (*.json)")

    if file_path[0] is not "":
        with open(file_path[0]) as f:
            loaded_data = json.load(f)
            motor_inc_vals = loaded_data["motor_inc_vals"]
            print(widgets)
            for id, val in motor_inc_vals.items():
                widgets["motors"][int(id)].inc_le.setText(str(val))
            move_abs_vals = loaded_data["move_abs_vals"]
            for id, loc in move_abs_vals.items():
                widgets["motors"][int(id)].move_abs_le.setText(str(loc))
            unit_option_val = loaded_data["unit_option_val"]
            ind = widgets["length_unit_combo_box"].findText(unit_option_val)
            widgets["length_unit_combo_box"].setCurrentIndex(ind)
            speed_vals = loaded_data["speed_vals"]
            for id, speed in speed_vals.items():
                speed_config = widgets["motor_speeds"][int(id)].set(float(speed))
