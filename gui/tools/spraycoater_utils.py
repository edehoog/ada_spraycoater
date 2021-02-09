from .common_utils import set_queue
from src.spraycoater.spraycoater_controller.point import Point
from src.spraycoater.tools.dicts_lists import length_conversion_map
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

    set_queue(q, key, c.draw_nozzle, [volume, volume_unit], {"return_after": True})

def spray_mist(sc_widget, c, q):
    volume = float(sc_widget.mist_volume_le.text())
    volume_unit = sc_widget.mist_volume_combo_box.currentText()
    speed = float(sc_widget.mist_flowrate_le.text())
    gen_power = float(sc_widget.mist_power_le.text())
    airflow = sc_widget.mist_airflow_combo_box.currentText()
    set_queue(q, key, c.mist, [volume, volume_unit, speed, gen_power, airflow], {"return_after": True})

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

def open_multi_line_setup(sc_widget, c, q):
    ml_widget = sc_widget.multi_line_widget
    ml_widget.show()

def open_controller_window(sc_widget, c, q):
    con_widget = sc_widget.controller_widget
    con_widget.show()

def length_unit_convert(in_val, in_unit, out_unit):
    return in_val*length_conversion_map[in_unit]/length_conversion_map[out_unit]

def multi_line_dispense(sc_widget, c, q):
    w = sc_widget.multi_line_widget
    # Parse increment path
    inc_x = float(w.x_inc_le.text())
    x_unit = w.x_inc_combo_box.currentText()
    inc_x_cm = length_unit_convert(inc_x, x_unit, "cm")
    inc_y = float(w.y_inc_le.text())
    y_unit = w.y_inc_combo_box.currentText()
    inc_y_cm = length_unit_convert(inc_y, y_unit, "cm")
    inc_path = Point({
                "x": inc_x_cm,
                "y": inc_y_cm,
                "z": 0,
                "z1": 0,
                "z2": 0}, units="cm")
    # Parse spray path
    spray_x = float(w.spray_length_x_le.text())
    x_unit = w.spray_length_x_combo_box.currentText()
    spray_x_cm = length_unit_convert(spray_x, x_unit, "cm")
    spray_y = float(w.spray_length_y_le.text())
    y_unit = w.spray_length_y_combo_box.currentText()
    spray_y_cm = length_unit_convert(spray_y, y_unit, "cm")
    spray_path = Point({
                "x": spray_x_cm,
                "y": spray_y_cm,
                "z": 0,
                "z1": 0,
                "z2": 0}, units="cm")
    z_height = float(w.z_height_le.text())
    z_unit = w.z_height_combo_box.currentText()
    z2_height = float(w.z2_height_le.text())
    z2_unit = w.z2_height_combo_box.currentText()
    num_lines = int(w.num_lines_le.text())
    rate = float(w.spray_rate_le.text())
    rate_unit = w.spray_rate_combo_box.currentText()
    t = float(w.spray_time_le.text())

    args_list = [inc_path, spray_path, t, z_height, z_unit, z2_height, \
                 z2_unit, num_lines, rate, rate_unit]
    set_queue(q, key, c.multi_line_dispense, args_list)

def spray_script(sc_widget, c, q):
    #  run = float(sc_widget.spray_script_le.text())
    set_queue(q, key, c.spray_script)