import tkinter as tk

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
