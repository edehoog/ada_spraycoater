from .common_utils import set_queue

# def set_queue(q, key, func, arg):
#     """
#     Add a command to be run in the queue, keyed by device.
#
#     Parameters:
#         key - typically the device name. For example: "hot_plate"
#         func - the function to be run
#         arg - arguments to feed to func
#     """
#     q[key].append([func, arg])

key = "cavro"

def home_btn_response(cavro_widget, c, q):
    """
    Homing sequence for a single motor axis
    """
    # c.home_axis(m.id)
    set_queue(q, key, c.home, [None])

def cavro_button_response(cavro=0,
                          w=0,
                          c=0,
                          q=0,
                          reverse=False,
                          wait_until_idle=False) -> None:
    """
    Takes in a motor control widget ID, and tells MotorController which
    motor to actuate, and with what parameters.
    The entire control widget is needed so that we know how fast to go,
    how far to move, and whether to jog or move once.

    Parameters:
        m - MotorControlWidget associated with the axis to move.
        w - Dictionary of all interactive widgets
        c - Motor controller
        reverse - Provides the direction to actuate the stage.
        wait_until_idle - Whether to use blocking or nonblocking movement.
    """
    # if m.is_jogging():
    #     move_jog(m, w, c, q, reverse=reverse, wait_until_idle=wait_until_idle)
    # else:
    #     move_relative(m, w, c, q, reverse=reverse, wait_until_idle=wait_until_idle)
    print(cavro.move_rel_unit)
    set_queue(q, key, c.move, [None])
