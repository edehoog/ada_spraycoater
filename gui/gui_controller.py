import tkinter as tk
from .gui_view import GUIView
from .motor_controller import MotorController
from zaber_motion import Units

class GUIController():
    # This class will be the brains behind the GUI. It should take care of logic
    # as well as send signals in response to GUI actions, but it should not be
    # directly responsible for actuation.
    def __init__(self, master):
        self.master = master
        self.count = 0

        self.update()
        self.motor_controller = MotorController()
        self.init_gui()

    def update(self):
        # Place processes that need to be constantly updated in here.
        self.master.after(1000, self.update)

    def init_gui(self):
        self.view = GUIView(self.master, num_motors=len(self.motor_controller.axes_list))

        #Take care of button mapping to function calls.
        #### Motor widgets
        for m_ctrl in self.view.motor_control_widgets:
            m_ctrl.pos_btn["command"] = lambda m = m_ctrl: self.move_motor(m, forward=True)
            m_ctrl.neg_btn["command"] = lambda m = m_ctrl: self.move_motor(m, forward=False)

        #Start the GUI mainloop.
        self.master.mainloop()


    #Takes in a motor control widget ID, and tells MotorController which
    #motor to actuate, and with what parameters.
    #The entire control widget is needed so that we know how fast to go,
    #how far to move, and whether to jog or move once.
    def move_motor(self, m, forward=True):
        #First, get numeric parameter.
        try:
            entry_val = float(m.inc_ent.get())
        except ValueError:
            print("Please enter a float/int.")
            return

        #Determine direction.
        if not forward:
            entry_val = -entry_val

        #Determine whether to jog or to increment.
        if m.is_jogging():
            self.motor_controller.jog(m.id, entry_val, units=Units.VELOCITY_MILLIMETRES_PER_SECOND)
        else:
            self.motor_controller.move(m.id, entry_val, units=Units.LENGTH_MILLIMETRES)
