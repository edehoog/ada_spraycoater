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
