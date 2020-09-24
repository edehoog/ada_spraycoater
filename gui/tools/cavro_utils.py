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

def set_unit_hot_plate(w, c, q) -> None:
    """
    Sets the temperature unit of the hot plate to either Celcius or Fahrenheit.
    """
    unit = w[key].unit_combo_box.currentText()
    #Hot plate takes the "C" or "F" to change units.
    #Use the first letter of the chosen option
    set_queue(q=q,
              key=key,
              func=c.set_temp_units,
              arg=[unit[0]])
