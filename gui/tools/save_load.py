import json
from PyQt5.QtWidgets import QFileDialog

saved_module_names = ["motor", "hot_plate", "nidaq", "arduino", "peristaltic"]

def save_values(widgets, master) -> None:
    """
    Open a dialog and save the current configuration to a JSON file.
    The data to save is up to the widget.
    """
    save_file_name = QFileDialog.getSaveFileName(master, caption="Save As", filter="JSON file (*.json);;All files (*.*)")
    if save_file_name[0] != "":
        # saved_module_names = ["motor", "hot_plate", "nidaq", "arduino", "peristaltic"]
        all_data = {}
        for name in saved_module_names:
            all_data[name] = widgets[name].export_for_save()
        with open(save_file_name[0], 'w') as f:
            json.dump(all_data, f, indent=4)

def load_values(widgets, master) -> None:
    """
    Load saved values from a JSON into the current configuration.
    The data to load is up to the widget.
    """
    # print("Import saved locations")
    file_path = QFileDialog.getOpenFileName(master, caption="Open", filter="JSON file (*.json)")

    if file_path[0] != "":
        with open(file_path[0]) as f:
            loaded_data = json.load(f)
            for name in saved_module_names:
                widgets[name].import_data(loaded_data[name])
