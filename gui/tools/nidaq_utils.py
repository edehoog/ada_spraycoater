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

key = "nidaq"

def set_plot_data_length(w, c, q) -> None:
    """
    Sets the number of lines to plot on the strip chart.
    """
    module = w[key].plot_combo_box.currentText()
    set_queue(q=q,
              key=key,
              func=w[key].set_plot_target,
              arg=[module, len(c.saved_data[module]["measurement"])])
