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
    set_queue(q, key, c.home, [cavro_widget.id])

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
    move_relative(cavro, w, c, q, reverse=reverse, wait_until_idle=wait_until_idle)

def move_relative(cavro, w, c, q, reverse=False, wait_until_idle=False) -> None:
    """
    Move an axis a relative distance from where it currently is.
    """
    try:
        distance = float(cavro.inc_le.text())
        distance_unit = cavro.inc_combo_box.currentText()
        # Encode direction into distance as well.
        # Multiply by 1 if reverse = True, -1 otherwise.
        distance *= (-1)**int(reverse)
        distance_in_counts = c.get_in_counts(cavro.id, distance, distance_unit)
        # speed = float(cavro.speed_le.text())
        # speed_unit = cavro.speed_combo_box.currentText()
        # speed_in_counts = c.get_in_counts(cavro.id, speed, speed_unit)

    except ValueError:
        print("Please enter a float/int for distance.")
        return
    # set_queue(q, key, c.move_rel_counts, [cavro.id, distance_in_counts, speed_in_counts])
    set_queue(q, key, c.move_rel_counts, [cavro.id, distance_in_counts])

def move_absolute(cavro, w, c, q, reverse=False, wait_until_idle=False) -> None:
    """
    Move an axis an absolute position.
    """
    try:
        loc = float(cavro.move_abs_le.text())
        loc_unit = cavro.move_abs_combo_box.currentText()
        # Encode direction into distance as well.
        # Multiply by 1 if reverse = True, -1 otherwise.
        loc *= (-1)**int(reverse)
        loc_in_counts = c.get_in_counts(cavro.id, loc, loc_unit)
        # speed = float(cavro.speed_le.text())
        # speed_unit = cavro.speed_combo_box.currentText()
        # speed_in_counts = c.get_in_counts(cavro.id, speed, speed_unit)

    except ValueError:
        print("Please enter a float/int for distance.")
        return
    # set_queue(q, key, c.move_abs_counts, [cavro.id, loc_in_counts, speed_in_counts])
    set_queue(q, key, c.move_abs_counts, [cavro.id, loc_in_counts])

def stop(cavro, c, q) -> None:
    """
    Stop a specific axis, selected by the motor widget.

    Parameters:
        m - The motor widget associated with the stage to stop.
    """
    c.stop(cavro.id)

def move_valve(cavro, c, q) -> None:
    """
    Move to a specific valve position.
    """
    set_queue(q, key, c.move_valve, [cavro.id, int(cavro.valve_combo_box.currentText())])

def set_speed(cavro, w, c, q) -> None:
    speed = float(cavro.speed_le.text())
    speed_unit = cavro.speed_combo_box.currentText()
    speed_in_counts = c.get_in_counts(cavro.id, speed, speed_unit)
    set_queue(q, key, c.set_speed, [cavro.id, None, speed_in_counts])

def load_water(cavro, c, q) -> None:
    """
    Move valve to reservoir position, draw up requested amount of water.
    Optionally return to start position
    """
    volume = float(cavro.load_water_le.text())
    volume_unit = cavro.load_water_combo_box.currentText()
    speed = float(cavro.speed_le.text())
    speed_unit = cavro.speed_combo_box.currentText()
    set_queue(q, key, c.load_water, [cavro.id, volume, volume_unit, True])

def purge_to_waste(cavro, c, q) -> None:
    """
    Move valve to waste position, expel all.
    Optionally return to start position
    """
    speed = float(cavro.speed_le.text())
    speed_unit = cavro.speed_combo_box.currentText()
    set_queue(q, key, c.purge_to_waste, [cavro.id, True])

def rinse(cavro, c, q) -> None:
    """
    Draw from reservoir and eject out of nozzle.
    """
    volume = float(cavro.rinse_le.text())
    volume_unit = cavro.rinse_combo_box.currentText()
    set_queue(q, key, c.rinse, [cavro.id, volume, volume_unit, True])


# def get_in_counts(controller, value=0, prev_type="mL"):
#     """
#     Translates from mL or % to counts speed.
#     """
#     if prev_type == "counts":
#         return value
#     elif prev_type == "mL":
#         val_counts = value / controller.syringe_volume_ml * controller.counts_per_stroke
#         return val_counts
#     elif prev_type == "uL":
#         val_counts = value / controller.syringe_volume_ml * controller.counts_per_stroke / 1000
#         return val_counts
#     elif prev_type == "%":
#         val_counts = value/100*controller.counts_per_stroke
#         return val_counts
