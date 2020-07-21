import tkinter as tk
from gui.gui_controller import GUIController

def main() -> None:
    """ Main thread for starting GUI. """
    #Build GUI and start
    root = tk.Tk()
    root.title("Zaber GUI")
    controller = GUIController(root)
if __name__ == "__main__":
    main()
