import tkinter as tk


# Class for the control of a linear stage.
# Having full control of a stage means:
#   - Moving the stage in arbitrary increments.
#   - Jogging the stage at an arbitrary speed.
#   - Moving the stage to an absolute location.
#   - Homing the stage.
#   - Getting/Setting speed parameters
#   - Providing some kind of update regarding the stage's current positon.
#   - Some kind of unit selection for length units (native, cm, mm, etc.

class MotorControlWidget(tk.Frame):
    def __init__(self, master, id=0, **kwargs):
        tk.Frame.__init__(self, master=master, **kwargs)
        self.id = id

        self.pos_btn = tk.Button(self, text="+")
        self.pos_btn.grid(row=1, column=0, columnspan=2, sticky='NESW')
        # self.pos_btn["command"] = lambda caller_id = id: print(caller_id)

        self.inc_ent = tk.Entry(self, justify='center', width=10)
        self.inc_ent.insert(tk.END, 0)
        self.inc_ent.grid(row=2, column=0)

        self.jogging_boolvar = tk.BooleanVar()
        self.jog_check = tk.Checkbutton(self, text='Jog', variable=self.jogging_boolvar)
        self.jog_check.grid(row=2, column=1)

        self.neg_btn = tk.Button(self, text="-")
        self.neg_btn.grid(row=3, column=0, columnspan=2, sticky='NESW')

        #Title last, so we can center the title over the frame.
        self.id_label = tk.Label(self, text="Device {}".format(self.id), justify='center')
        self.id_label.grid(row=0, column=0, columnspan=self.grid_size()[0])

    def is_jogging(self):
        return self.jogging_boolvar.get()
