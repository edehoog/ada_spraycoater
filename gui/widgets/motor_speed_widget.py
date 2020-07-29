import tkinter as tk
from .entry_widget import EntryWidget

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
