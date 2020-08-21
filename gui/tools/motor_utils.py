from zaber_motion import Units
from gui.tools.dicts_lists import zaber_length_units, zaber_velocity_units
# import re #For parsing serial number, device names

# velocity_units = {"nm" : Units.VELOCITY_NANOMETRES_PER_SECOND,
#                      "um" : Units.VELOCITY_MICROMETRES_PER_SECOND,
#                      "mm" : Units.VELOCITY_MILLIMETRES_PER_SECOND,
#                      "cm" : Units.VELOCITY_CENTIMETRES_PER_SECOND,
#                      "m" : Units.VELOCITY_METRES_PER_SECOND,
#                      "in (sacrilegious)" : Units.VELOCITY_INCHES_PER_SECOND,
#                      }
# length_units = {"nm" : Units.LENGTH_NANOMETRES,
#                      "um" : Units.LENGTH_MICROMETRES,
#                      "mm" : Units.LENGTH_MILLIMETRES,
#                      "cm" : Units.LENGTH_CENTIMETRES,
#                      "m" : Units.LENGTH_METRES,
#                      "in (sacrilegious)" : Units.LENGTH_INCHES,
#                      }

def get_positions(c, units) -> list:
    """ Get the position of each axis"""
    return c.get_positions()

def get_axis_names(c) -> list:
    """ Get the name of the axis, given the device ID """
    return c.get_axis_names()

def get_selected_length_unit(widgets) -> Units:
    """ Returns the currently selected length unit in zaber unit form. """
    unit_str = widgets["length_unit_combo_box"].currentText()
    length_unit = zaber_length_units[unit_str]
    return length_unit

def get_selected_velocity_unit(widgets) -> Units:
    """ Returns the currently selected length unit in zaber unit form. """
    unit_str = widgets["length_unit_combo_box"].currentText()
    vel_unit = zaber_velocity_units[unit_str]
    return vel_unit

def motor_button_response(m=0,
                          w=0,
                          c=0,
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
        distance = float(m.inc_le.text())
        # Encode direction into distance as well.
        # Multiply by 1 if reverse = True, -1 otherwise.
        distance *= (-1)**int(reverse)
    except ValueError:
        print("Please enter a float/int for distance.")
        return
    u = get_selected_length_unit(w)
    c.move_relative(m.id, distance, units=u, wait_until_idle=wait_until_idle)

def move_absolute(m, w, c, wait_until_idle=False) -> None:
    """
    Move a specific axes to a location set by the motor widget.

    Parameters:
        m - MotorControlWidget associated with the axis to move.
        wait_until_idle - Whether to have blocking movement.
    """
    # Get location to move to.
    loc = float(m.move_abs_le.text())
    units = get_selected_length_unit(w)
    c.move_absolute(m.id, loc, units, wait_until_idle=wait_until_idle)

def stop(m, c) -> None:
    """
    Stop a specific axis, selected by the motor widget.

    Parameters:
        m - The motor widget associated with the stage to stop.
    """
    c.stop(m.id)

def stop_all(w, c) -> None:
    """
    Stop all axes.
    Could also use device.all_axes.stop(), but if we have multiple devices
    we'd have to iterate over all devices.
    Each axis is already assigned to a control widget, just iterate over that.
    """
    for m in w["motors"]:
        stop(m, c)

def move_absolute_all(w, c, wait_until_idle=False) -> None:
    """
    Move all axes to the locations set on the motor widgets.

    Parameters:
        wait_until_idle - Whether to have blocking movement.
    """
    for m in w["motors"]:
        move_absolute(m, w, c, wait_until_idle=wait_until_idle)

def set_speed(m, c):
    speed = float(m.speed_le.text())
    unit = zaber_velocity_units[m.length_scale_combo_box.currentText()]
    c.set_speed(m.id, speed, unit)