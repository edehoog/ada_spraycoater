import tkinter as tk

# Class for a option menu a.k.a. dropdown list, with a less
# ridiculous access method.
class OptionMenuWidget(tk.OptionMenu):
    def __init__(self, master, choices, **kwargs):
        self.var = tk.StringVar()
        self.var.set(choices[0])
        self.choices = choices
        tk.OptionMenu.__init__(self, master, self.var, *choices, **kwargs)

    def get(self):
        return self.var.get()

    def set_ind(self, ind):
        if ind < len(self.choices):
            self.var.set(self.choices(ind))

    def set_val(self, val):
        self.var.set(val)

# Class for a checkbox with a less ridiculous access method.
class CheckButtonWidget(tk.Checkbutton):
    def __init__(self, master, **kwargs):
        self.var = tk.BooleanVar()
        tk.Checkbutton.__init__(self, master, variable=self.var, **kwargs)

    def get(self):
        return self.var.get()

# Class for the control of a linear stage.
# Having full control of a stage means:
#   - Moving the stage in arbitrary increments.
#   - Jogging the stage at an arbitrary speed.
#   - Moving the stage to an absolute location.
#   - Homing the stage.
#   - Getting/Setting speed parameters
#   - Providing some kind of update regarding the stage"s current positon.
#   - Some kind of unit selection for length units (native, cm, mm, etc.
#   - Stop button
class MotorControlWidget(tk.Frame):
    def __init__(self, master, id=0, **kwargs):
        tk.Frame.__init__(self, master=master, **kwargs)
        self.id = id
        self.validate_command = self.register(self.validate)
        self.pos_btn = tk.Button(self, text="▲")
        self.inc_ent = tk.Entry(self,
                                justify="center",
                                width=10,
                                validate="key",
                                validatecommand=(self.validate_command, "%P"))
        self.inc_ent.insert(tk.END, 0)
        self.jog_check = CheckButtonWidget(self, text="Jog")
        self.neg_btn = tk.Button(self, text="▼")
        self.id_label = tk.Label(self,
                                 text="Device {}".format(self.id),
                                 justify="center"
                                 )
        self.move_abs_ent = tk.Entry(self,
                                     justify="center",
                                     width=10,
                                     validate="key",
                                     validatecommand=(self.validate_command, "%P"))
        self.move_abs_ent.insert(tk.END, 0)
        self.move_abs_btn = tk.Button(self, text="Go")
        self.stop_btn = tk.Button(self, text="STOP", fg="red")

        self.pos_btn.grid(row=1, column=0, columnspan=2, sticky="NESW")
        self.inc_ent.grid(row=2, column=0)
        self.jog_check.grid(row=2, column=1)
        self.neg_btn.grid(row=3, column=0, columnspan=2, sticky="NESW")
        self.move_abs_ent.grid(row=4, column=0)
        self.move_abs_btn.grid(row=4, column=1, sticky="NESW")
        self.stop_btn.grid(row=5, column=0, columnspan=2, sticky="NESW")
        #ID label last, so we can center the title over the frame.
        self.id_label.grid(row=0, column=0, columnspan=self.grid_size()[0])

    def is_jogging(self):
        return self.jog_check.get()

    def validate(self, value):
        try:
            float(value)
            return True
        except ValueError:
            return False
