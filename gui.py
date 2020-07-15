import tkinter as tk
from gui_controller import GUIController

def main():
    #Build GUI and start
    root = tk.Tk()
    root.title("Zaber GUI")
    controller = GUIController(root)
    # root.mainloop()

if __name__ == "__main__":
    main()
