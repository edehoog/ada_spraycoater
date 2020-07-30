import json
import tkinter as tk
from tkinter import filedialog

def save_values(widgets) -> None:
    """ Open a dialog and save the current configuration to a JSON file. """
    print("Save locations")
    save_file_name = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=(("JSON file", "*.json"),("All Files", "*.*"))
                )
    if save_file_name:
        motor_inc_vals = {}
        move_abs_vals = {}
        for m in widgets["motor_widgets"]:
            motor_inc_vals[m.id] = m.inc_ent.get()
            move_abs_vals[m.id] = m.move_abs_ent.get()
        speed_vals = {}
        for id, speed_widget in enumerate(widgets["motor_speed_widgets"]):
            speed_vals[id] = speed_widget.get()
        unit_option_val = widgets["length_unit_opt_menu"].get()

        all_data = {"motor_inc_vals": motor_inc_vals,
                    "move_abs_vals": move_abs_vals,
                    "unit_option_val": unit_option_val,
                    "speed_vals": speed_vals
                   }
        with open(save_file_name, 'w') as f:
            json.dump(all_data, f, indent=4)

def load_values(widgets) -> None:
    """ Load saved values from a JSON into the current configuration. """
    print("Import saved locations")
    file_path = filedialog.askopenfilename()
    if file_path:
        with open(file_path) as f:
            loaded_data = json.load(f)
            motor_inc_vals = loaded_data["motor_inc_vals"]
            for id, val in motor_inc_vals.items():
                entry = widgets["motor_widgets"][int(id)].inc_ent
                entry.insert(tk.END, float(val))
            move_abs_vals = loaded_data["move_abs_vals"]
            for id, loc in move_abs_vals.items():
                entry = widgets["motor_widgets"][int(id)].move_abs_ent
                entry.insert(tk.END, float(loc))
            unit_option_val = loaded_data["unit_option_val"]
            widgets["length_unit_opt_menu"].set_val(unit_option_val)
            speed_vals = loaded_data["speed_vals"]
            for id, speed in speed_vals.items():
                speed_config = widgets["motor_speed_widgets"][int(id)].set(float(speed))
