import tkinter as tk
from gui.gui_controller import GUIController

def main():
    #Build GUI and start
    root = tk.Tk()
    root.title("Zaber GUI")
    # root.geometry('500x500')
    controller = GUIController(root)
if __name__ == "__main__":
    main()
