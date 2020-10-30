def set_queue(q, key, func, arg=[], kwarg={}):
    """
    Add a command to be run in the queue, keyed by device.

    Parameters:
        key - typically the device name. For example: "hot_plate"
        func - the function to be run
        arg - arguments to feed to func
    """
    q[key].append([func, arg, kwarg])
