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

key = "combo"

def draw_nozzle(combo_widget, c, q):
    volume = float(combo_widget.draw_nozzle_le.text())
    volume_unit = combo_widget.draw_nozzle_combo_box.currentText()
    set_queue(q, key, c.draw_nozzle, [volume, volume_unit, True])

def spray_mist(combo_widget, c, q):
    volume = float(combo_widget.mist_le.text())
    volume_unit = combo_widget.mist_combo_box.currentText()
    set_queue(q, key, c.mist, [volume, volume_unit, True])
