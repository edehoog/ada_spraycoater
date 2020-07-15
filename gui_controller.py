import tkinter as tk
from gui_view import GUIView

class GUIController():
    # This class will be the brains behind the GUI. It should take care of logic
    # as well as send signals in response to GUI actions, but it should not be
    # directly responsible for actuation.
    def __init__(self, master):
        self.master = master

        self.view = GUIView(self.master)

        print("About to update for the first time.")
        self.update()
        self.view.start_gui()


    def update(self):
        print("Updating")
        self.master.after(2000, self.update)
