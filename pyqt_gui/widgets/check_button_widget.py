import tkinter as tk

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
