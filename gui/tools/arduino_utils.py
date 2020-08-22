from .common_utils import set_queue

# def set_queue(q, key, func, arg):
#     """
#     Add a command to be run in the queue, keyed by device.
#
#     Parameters:
#         key - typically the device name. For example: "hot_plate"
#         func - the function to be run
#         arg - list of arguments to feed to func. Arguments get unpacked, so use a list even if only 1 argument.
#     """
#     q[key].append([func, arg])
key = "arduino"

def set_button_response(r, w, c, q):
    """
    Sets a single relay according to ID and the widget's radio button.
    """
    r.update_status_label()
    if r.status_label.text() == "High":
        set_queue(q, key, c.set_high, [r.id])
    else:
        set_queue(q, key, c.set_low, [r.id])

def set_all_button_response(w, c, q):
    """
    Sets all of the relays simultaneously according to the radio buttons.
    """
    state_strs = []
    # print(w, c, q)
    for r in w[key].relays:
        state_strs.append(r.get_checked_radio_button().text())
    set_queue(q, key, c.set_all, [state_strs])