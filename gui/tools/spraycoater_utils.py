from .common_utils import set_queue
from spraycoater_controller.point import Point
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

key = "spraycoater"

def draw_nozzle(sc_widget, c, q):
    volume = float(sc_widget.draw_nozzle_le.text())
    volume_unit = sc_widget.draw_nozzle_combo_box.currentText()

    # set_queue(q, key, c.draw_nozzle, [volume, volume_unit, True])
    set_queue(q, key, c.draw_nozzle, [volume, volume_unit], {"return_after": True})

def spray_mist(sc_widget, c, q):
    volume = float(sc_widget.mist_le.text())
    volume_unit = sc_widget.mist_combo_box.currentText()
    set_queue(q, key, c.mist, [volume, volume_unit], {"return_after": True})

def drop_and_extend(sc_widget, c, q):
    drop_length = sc_widget.drop_and_extend_le.text()
    drop_unit = sc_widget.drop_and_extend_combo_box.currentText()
    set_queue(q, key, c.drop_and_extend, [drop_length, drop_unit])

def move_to_slide(id, sc_widget, c, q):
    set_queue(q, key, c.move_to_slide, [id])

def move_to_tray(id, sc_widget, c, q):
    set_queue(q, key, c.move_to_tray, [id])

def dispense_and_move(sc_widget, c, q):
    x = float(sc_widget.dispense_and_move_x_le.text())
    y = float(sc_widget.dispense_and_move_y_le.text())
    t = float(sc_widget.dispense_and_move_t_le.text())
    r = float(sc_widget.dispense_and_move_r_le.text())
    path = Point({
                "x": x,
                "y": y,
                "z": 0,
                "z1": 0,
                "z2": 0}, units="cm")
    set_queue(q, key, c.dispense_and_move, [path, t, r])

def dispense_on_all(sc_widget, c, q):
    x = float(sc_widget.dispense_and_move_x_le.text())
    y = float(sc_widget.dispense_and_move_y_le.text())
    t = float(sc_widget.dispense_and_move_t_le.text())
    r = float(sc_widget.dispense_and_move_r_le.text())
    path = Point({
                "x": x,
                "y": y,
                "z": 0,
                "z1": 0,
                "z2": 0}, units="cm")
    set_queue(q, key, c.dispense_on_all, [path, t, r])
