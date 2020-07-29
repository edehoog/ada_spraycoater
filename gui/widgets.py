import tkinter as tk

class OptionMenuWidget(tk.OptionMenu):
    """
    Class for a option menu a.k.a. dropdown list, with a less
    ridiculous access method. Inherits tk.OptionMenu.

    Class attributes:
        var - a tk.StringVar used to access the selected value.
        master - Parent to this widget.
        choices - a list of values for populating the menu.
    """
    def __init__(self, master, choices, **kwargs) -> None:
        """
        Initialize the choice to the first available choice
        and initialize inherited class.

        Parameters:
            master - Parent to this widget, should be a tk widget.
            choices - list of values for populating the menu.
        """
        self.var = tk.StringVar()
        self.choices = choices
        self.var.set(choices[0])
        tk.OptionMenu.__init__(self, master, self.var, *choices, **kwargs)

    def get(self) -> str:
        """ Returns the currently selected value as a string. """
        return self.var.get()

    def set_ind(self, ind) -> None:
        """
        Sets the currently selected value based on index in self.choices.

        Parameters:
            ind - integer representing selected value's index.
        """

        if ind < len(self.choices):
            self.var.set(self.choices(ind))

    def set_val(self, val) -> None:
        """
        Sets the currently selected value by providing a value.

        Parameters:
            val : string to set the OptionMenu to.
        """
        self.var.set(val)

class CheckButtonWidget(tk.Checkbutton):
    """
    Class for a checkbox with a less ridiculous access method. Inherits
    tk.Checkbutton.

    Class parameters:
        master - Parent to this widget, should be a tk widget.
        var - a tk.BooleanVar holding the current selection.
    """
    def __init__(self, master, **kwargs) -> None:
        """
        Initialize the inherited class, and create the BooleanVar
        to set/get from.

        Parameters:
            master - Parent to this widget, should be a tk widget.
            var - tk.BooleanVar holding the current selection.
        """
        self.var = tk.BooleanVar()
        tk.Checkbutton.__init__(self, master, variable=self.var, **kwargs)

    def get(self) -> bool :
        """
        Returns the status of the Checkbox.
        """
        return self.var.get()

class MotorSpeedWidget(tk.Frame):
    """
    Widget containing a label and an entry.
    """
    def __init__(self, master, id, **kwargs):
        tk.Frame.__init__(self, master=master, **kwargs)
        self.id = id
        self.validate_command = self.register(self.validate_numeric)
        self.id_label = tk.Label(self,
                                 text="Axis {} speed: ".format(self.id),
                                 justify="center"
                                 )
        self.speed_ent = EntryWidget(self,
                                   justify="center",
                                   width=10,
                                   validate="key",
                                   validatecommand=(self.validate_command, "%P")
                                   )
        self.speed_ent.insert(tk.END, 0)
        self.id_label.grid(row=0, column=0)
        self.speed_ent.grid(row=0, column=1)

    def get(self):
        return self.speed_ent.get()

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

    def set(self, val):
        self.speed_ent.insert(tk.END, val)

class EntryWidget(tk.Entry):
    """ tk.Entry widget with select all functionality. """
    def __init__(self, master, **kwargs):
        tk.Entry.__init__(self, master, **kwargs)
        self.bind("<Control-KeyRelease-a>", self.select_all)

    def select_all(self, event):
        """ Callback to select all text in entry. """
        #Select text in the widget
        event.widget.select_range(0, 'end')
        #Move cursor to the end
        event.widget.icursor('end')

    def insert(self, range, val, **kwargs):
        tk.Entry.delete(self, 0, tk.END)
        tk.Entry.insert(self, range, val)

class HotPlateControlWidget(tk.Frame):
    def __init__(self, master, **kwargs) -> None:
        tk.Frame.__init__(self, master=master, **kwargs)
        self.validate_command = self.register(self.validate_numeric)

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

class MotorControlWidget(tk.Frame):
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
        tk.Frame.__init__(self, master=master, **kwargs)
        self.id = id
        self.validate_command = self.register(self.validate_numeric)
        self.pos_btn = tk.Button(self, text="▲", takefocus=0)
        self.inc_ent = EntryWidget(self,
                                   justify="center",
                                   width=10,
                                   validate="key",
                                   validatecommand=(self.validate_command, "%P"))
        self.inc_ent.insert(tk.END, 0)
        self.jog_check = CheckButtonWidget(self, text="Jog", takefocus=0)
        self.neg_btn = tk.Button(self, text="▼",takefocus=0)
        self.id_label = tk.Label(self,
                                 text="Axis {}".format(self.id),
                                 justify="center"
                                 )
        self.move_abs_ent = EntryWidget(self,
                                     justify="center",
                                     width=10,
                                     validate="key",
                                     validatecommand=(self.validate_command, "%P"))
        self.move_abs_ent.insert(tk.END, 0)

        self.move_abs_btn = tk.Button(self, text="Go", takefocus=0)
        self.stop_btn = tk.Button(self, text="STOP", fg="red", takefocus=0)

        self.pos_btn.grid(row=1, column=0, columnspan=2, sticky="NESW")
        self.inc_ent.grid(row=2, column=0)
        self.jog_check.grid(row=2, column=1)
        self.neg_btn.grid(row=3, column=0, columnspan=2, sticky="NESW")
        self.move_abs_ent.grid(row=4, column=0)
        self.move_abs_btn.grid(row=4, column=1, sticky="NESW")
        self.stop_btn.grid(row=5, column=0, columnspan=2, sticky="NESW")
        #ID label last, so we can center the title over the frame.
        self.id_label.grid(row=0, column=0, columnspan=self.grid_size()[0])

    def is_jogging(self) -> bool:
        """ Returns the state of the jogging checkbox. """
        return self.jog_check.get()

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
