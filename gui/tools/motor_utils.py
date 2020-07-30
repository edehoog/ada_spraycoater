from zaber_motion import Units

velocity_units = {"nm" : Units.VELOCITY_NANOMETRES_PER_SECOND,
                     "um" : Units.VELOCITY_MICROMETRES_PER_SECOND,
                     "mm" : Units.VELOCITY_MILLIMETRES_PER_SECOND,
                     "cm" : Units.VELOCITY_CENTIMETRES_PER_SECOND,
                     "m" : Units.VELOCITY_METRES_PER_SECOND,
                     "in (sacrilegious)" : Units.VELOCITY_INCHES_PER_SECOND,
                     }
length_units = {"nm" : Units.LENGTH_NANOMETRES,
                     "um" : Units.LENGTH_MICROMETRES,
                     "mm" : Units.LENGTH_MILLIMETRES,
                     "cm" : Units.LENGTH_CENTIMETRES,
                     "m" : Units.LENGTH_METRES,
                     "in (sacrilegious)" : Units.LENGTH_INCHES,
                     }

def get_selected_length_unit(widgets) -> Units:
    """ Returns the currently selected length unit in zaber unit form. """
    unit_str = widgets["length_unit_opt_menu"].get()
    length_unit = length_units[unit_str]
    return length_unit


def get_selected_velocity_unit(widgets) -> Units:
    """ Returns the currently selected length unit in zaber unit form. """
    unit_str = widgets["length_unit_opt_menu"].get()
    vel_unit = velocity_units[unit_str]
    return vel_unit

def motor_button_response(m,
                          w,
                          c,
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
    if m.is_jogging():
        move_jog(m, w, c, reverse=reverse, wait_until_idle=wait_until_idle)
    else:
        move_relative(m, w, c, reverse=reverse, wait_until_idle=wait_until_idle)

def move_jog(m, w, c, reverse=False, wait_until_idle=False):
    """
    Jog an axis, using speeds from the speed config page.

    Parameters:
        m - The motor_id in question
        w - Dictionary of all interactive widgets
        c - Motor controller
    """
    try:
        speed = float(w["motor_speeds"][m.id].get())
        # Encode direction into speed as well.
        # Multiply by 1 if reverse = True, -1 otherwise.
        speed *= (-1)**int(reverse)
    except ValueError:
        print("Please enter a float/int for speed.")
        return
    u = get_selected_velocity_unit(w)
    c.jog(m.id, speed, units=u)

def move_relative(m, w, c, reverse=False, wait_until_idle=False) -> None:
    """
    Move an axis a relative distance from where it currently is.
    """
    try:
        distance = float(m.inc_ent.get())
        # Encode direction into distance as well.
        # Multiply by 1 if reverse = True, -1 otherwise.
        distance *= (-1)**int(reverse)
    except ValueError:
        print("Please enter a float/int for distance.")
        return
    u = get_selected_length_unit(w)
    c.move_relative(m.id, distance, units=u, wait_until_idle=wait_until_idle)
