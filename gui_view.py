import tkinter as tk

class GUIView(tk.Frame):
    def __init__(self, master=None):
        tk.Frame.__init__(self, master, width=1000, height=1000)
        self.grid()

    def start_gui(self, ok=True):
        if ok:
            self.mainloop()
        else:
            self.master.destroy()
