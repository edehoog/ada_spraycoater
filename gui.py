import tkinter as tk
from tkinter import ttk
from gui.gui_controller import GUIController

def main() -> None:
    """ Main thread for starting GUI. """
    #Build GUI and start
    root = tk.Tk()
    root.title("Boreas v0.1")
    notebook = ttk.Notebook(root)
    notebook.pack()
    controller = GUIController(notebook)
if __name__ == "__main__":
    main()
