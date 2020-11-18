from zaber_motion import Units
from tools.dicts_lists import zaber_length_units, zaber_velocity_units, zaber_ang_position_units, zaber_ang_velocity_units
from .common_utils import set_queue
# import re #For parsing serial number, device names

key = "motors"

def motor_button_response(m=0,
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
    if m.is_jogging():
        move_jog(m, w, c, q, reverse=reverse, wait_until_idle=wait_until_idle)
    else:
        move_relative(m, w, c, q, reverse=reverse, wait_until_idle=wait_until_idle)

def move_jog(m, w, c, q, reverse=False, wait_until_idle=False):
    """
    Jog an axis, using speeds from the speed config page.

    Parameters:
        m - The motor_id in question
        w - Dictionary of all interactive widgets
        c - Motor controller
    """
    try:
        speed = float(c.speeds[m.id])
        # speed = float(w["motor_speeds"][m.id].get())
        # Encode direction into speed as well.
        # Multiply by 1 if reverse = True, -1 otherwise.
        speed *= (-1)**int(reverse)
    except ValueError:
        print("Please enter a float/int for speed.")
        return
    u = c.units_list[m.id]
    # c.jog(m.id, speed, units=u)
    set_queue(q, key, c.jog, [m.id, speed, u])

def move_relative(m, w, c, q, reverse=False, wait_until_idle=False) -> None:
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
    u = c.units_list[m.id]
    # c.move_relative(m.id, distance, units=u, wait_until_idle=wait_until_idle)
    set_queue(q, key, c.move_relative, [m.id, distance, u, wait_until_idle])

def move_absolute(m, w, c, q, wait_until_idle=False) -> None:
    """
    Move a specific axes to a location set by the motor widget.

    Parameters:
        m - MotorControlWidget associated with the axis to move.
        wait_until_idle - Whether to have blocking movement.
    """
    # Get location to move to.
    loc = float(m.move_abs_le.text())
    u = c.units_list[m.id]
    # c.move_absolute(m.id, loc, u, wait_until_idle=wait_until_idle)
    set_queue(q, key, c.move_absolute, [m.id, loc, u, wait_until_idle])

def stop(m, c, q) -> None:
    """
    Stop a specific axis, selected by the motor widget.

    Parameters:
        m - The motor widget associated with the stage to stop.
    """
    c.stop(m.id)
    # set_queue(q, key, c.stop, [m.id])

def stop_all(w, c, q) -> None:
    """
    Stop all axes.
    Could also use device.all_axes.stop(), but if we have multiple devices
    we'd have to iterate over all devices.
    Each axis is already assigned to a control widget, just iterate over that.
    """
    for m in w["motors"]:
        stop(m, c, q)

def move_absolute_all(w, c, q, wait_until_idle=False) -> None:
    """
    Move all axes to the locations set on the motor widgets.

    Parameters:
        wait_until_idle - Whether to have blocking movement.
    """
    for m in w["motors"]:
        move_absolute(m, w, c, q, wait_until_idle=wait_until_idle)

def set_speed(m, c, q):
    """
    Sets the speed of the stage, using the correct velocity unit.
    """
    speed = float(m.speed_le.text())
    unit = m.length_scale_combo_box.currentText()
    # c.set_speed(m.id, speed, unit)
    set_queue(q, key, c.set_speed, [m.id, speed, unit])

def set_length_scale(m, c, q):
    """
    Sets the length scale for the motor. Distances and speeds will both be adjusted to match this length scale.
    """
    # print(m.id, m.length_scale_combo_box.currentText())
    # c.set_length_unit(m.id, m.length_scale_combo_box.currentText())
    set_queue(q, key, c.set_length_unit, [m.id, m.length_scale_combo_box.currentText()])

def home_btn_response(m, c, q):
    """
    Homing sequence for a single motor axis
    """
    # c.home_axis(m.id)
    set_queue(q, key, c.home_axis, [m.id])

def home_all_btn_response(c, q):
    """
    Homing sequence for all motor axes
    """
    # c.home_all_axes()
    set_queue(q, key, c.home_all_axes, [None])
