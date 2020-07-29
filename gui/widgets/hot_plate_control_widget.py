import tkinter as tk
from .entry_widget import EntryWidget
from .option_menu_widget import OptionMenuWidget

class HotPlateControlWidget(tk.Frame):
    def __init__(self, master, **kwargs) -> None:
        tk.Frame.__init__(self, master=master, **kwargs)
        self.validate_command = self.register(self.validate_numeric)
        self.create_info_frame()
        self.create_control_frame()
        self.create_global_button_frame()

    def create_info_frame(self):
        # Widget creation
        ## Information display on left side
        info_frame = tk.Frame(self, padx=5)
        serial_number_label = tk.Label(info_frame, text="SN: ")
        self.serial_number_var = tk.StringVar()
        serial_number_display = tk.Label(info_frame, textvariable=self.serial_number_var)

        unit_label = tk.Label(info_frame, text="Temperature Units: ")
        self.unit_var = tk.StringVar()
        unit_display = tk.Label(info_frame, textvariable=self.unit_var)

        plate_temp_label = tk.Label(info_frame, text="Plate temp (meas.): ")
        self.plate_temp_var = tk.StringVar()
        plate_temp_display = tk.Label(info_frame, textvariable=self.plate_temp_var)

        probe_temp_label = tk.Label(info_frame, text="Probe temp (meas.): ")
        self.probe_temp_var = tk.StringVar()
        probe_temp_display = tk.Label(info_frame, textvariable=self.probe_temp_var)

        current_target_temp_label = tk.Label(info_frame, text="Target temp: ")
        self.target_temp_var = tk.StringVar()
        current_target_temp_display = tk.Label(info_frame, textvariable=self.target_temp_var)

        current_target_ramp_label = tk.Label(info_frame, text="Target ramp: ")
        self.target_ramp_var = tk.StringVar()
        current_target_ramp_display = tk.Label(info_frame, textvariable=self.target_ramp_var)

        current_timer_label = tk.Label(info_frame, text="Timer: ")
        self.timer_var = tk.StringVar()
        current_timer_display = tk.Label(info_frame, textvariable=self.timer_var)

        serial_number_label.grid(row=0, column=0)
        serial_number_display.grid(row=0, column=1)
        unit_label.grid(row=1, column=0)
        unit_display.grid(row=1, column=1)
        plate_temp_label.grid(row=2, column=0)
        plate_temp_display.grid(row=2, column=1)
        probe_temp_label.grid(row=3, column=0)
        probe_temp_display.grid(row=3, column=1)
        current_target_temp_label.grid(row=4, column=0)
        current_target_temp_display.grid(row=4, column=1)
        current_target_ramp_label.grid(row=5, column=0)
        current_target_ramp_display.grid(row=5, column=1)
        current_timer_label.grid(row=6, column=0)
        current_timer_display.grid(row=6, column=1)
        info_frame.grid(row=0, column=0)

    def create_control_frame(self):
        ## Control display on right side
        control_frame = tk.Frame(self, padx=5)

        set_unit_label = tk.Label(control_frame, text="Set units: ")
        self.unit_option_menu = OptionMenuWidget(control_frame, ["Celcius", "Fahrenheit"])
        self.set_unit_btn = tk.Button(control_frame, text="Set", takefocus=0)

        set_target_temp_label = tk.Label(control_frame, text="Set temp. (°): ")
        self.set_target_temp_ent = EntryWidget(control_frame,
                                               justify="center",
                                               width=10,
                                               validate="key",
                                               validatecommand=(self.validate_command, "%P"))
        self.set_target_temp_ent.insert(tk.END, 0)
        self.set_target_temp_btn = tk.Button(control_frame, text="Set", takefocus=0)

        set_target_ramp_label = tk.Label(control_frame, text="Set ramp (/hour): ")
        self.set_target_ramp_ent = EntryWidget(control_frame,
                                               justify="center",
                                               width=10,
                                               validate="key",
                                               validatecommand=(self.validate_command, "%P"))
        self.set_target_ramp_ent.insert(tk.END, 0)
        self.set_target_ramp_btn = tk.Button(control_frame, text="Set", takefocus=0)

        set_timer_label = tk.Label(control_frame, text="Timer (hhmmss): ")
        self.set_timer_ent = EntryWidget(control_frame,
                                         justify="center",
                                         width=10,
                                         validate="key",
                                         validatecommand=(self.validate_command, "%P"))
        self.set_timer_ent.insert(tk.END, 0)
        self.set_timer_btn = tk.Button(control_frame, text="Set", takefocus=0)

        set_unit_label.grid(row=0, column=0)
        self.unit_option_menu.grid(row=0, column=1)
        self.set_unit_btn.grid(row=0, column=2)
        set_target_temp_label.grid(row=1, column=0)
        self.set_target_temp_ent.grid(row=1, column=1)
        self.set_target_temp_btn.grid(row=1, column=2)
        set_target_ramp_label.grid(row=2, column=0)
        self.set_target_ramp_ent.grid(row=2, column=1)
        self.set_target_ramp_btn.grid(row=2, column=2)
        set_timer_label.grid(row=3, column=0)
        self.set_timer_ent.grid(row=3, column=1)
        self.set_timer_btn.grid(row=3, column=2)

        control_frame.grid(row=0, column=1)

    def create_global_button_frame(self):
        global_button_frame = tk.Frame(self, pady=5)
        self.set_all_btn = tk.Button(global_button_frame, text="Set all", takefocus=0)
        self.stop_btn = tk.Button(global_button_frame, text="Stop", takefocus=0, fg="red")

        self.set_all_btn.grid(row=0, column=0)
        self.stop_btn.grid(row=0, column=1)
        global_button_frame.grid(row=1, column=1)

    def validate_numeric(self, value) -> bool:
        """
        Returns True if value can be casted to float, otherwise False.

        Parameters:
            value - the value to test for float casting.
        """
        try:
            if value == "":
                return True
            float(value)
            return True
        except ValueError:
            return False
