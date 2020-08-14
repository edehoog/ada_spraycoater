def set_queue(q, key, func, arg):
    """
    Add a command to be run in the queue, keyed by device.

    Parameters:
        key - typically the device name. For example: "hot_plate"
        func - the function to be run
        arg - arguments to feed to func
    """
    q[key].append([func, arg])

def set_button_response(r, w, c, q):
    r.update_status_label()
    if r.status_label.text() == "High":
        # set_high(r.id, c)
        set_queue(q, "arduino", c.set_high, r.id)
    else:
        set_queue(q, "arduino", c.set_low, r.id)

def set_all_button_response(w, c, q):
    state_strs = []
    # print(w, c, q)
    for r in w["arduino"].relays:
        state_strs.append(r.get_checked_radio_button().text())
    set_queue(q, "arduino", c.set_all, state_strs)