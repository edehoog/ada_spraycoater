from .common_utils import set_queue
from spraycoater_controller.point import Point
from tools.dicts_lists import length_conversion_map
from spraycoater_controller.dicts_lists import spraycoater_maps
import pygame
from collections.abc import Iterable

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

# Issue commands as the spraycoater.
key = "spraycoater"

button_mapping = {
                    "X": 0,
                    "CIRCLE": 1,
                    "TRIANGLE": 2,
                    "SQUARE": 3,
                    "L1": 4,
                    "R1": 5,
                    "L2": 6,
                    "R2": 7,
                    "SHARE": 8,
                    "OPTIONS": 9,
                    "PS4 ON BUTTON": 10,
                    "LEFT ANALOG PRESS": 11,
                    "RIGHT ANALOG PRESS": 12
                 }
dpad_order = {0: "x", 1: "y"}
id_to_axis_map = {0: "x", 1: "y", 2: "L2", 4: "z", 5: "R2"}
axis_to_id_map = {v: k for k, v in id_to_axis_map.items()}

# C HERE IS THE COLLECTION OF ALL CONTROLLERS.
# MAKE SURE TO SELECT THE CORRECT CONTROLLER BEFORE QUEUEING A COMMAND.

def ax_2_id(axes):
    if not isinstance(axes, Iterable):
        axes = [axes]
    # axes is now a list of axes.
    ids = [axis_to_id_map[ax] for ax in axes]
    return ids

def motor_motion(axis, val):
    # print(axis, val)
    motor_id = spraycoater_maps["axis_order"][axis]
    if abs(val) < 0.1:
        set_queue(q, "motors", c["motors"].stop, [motor_id])
        return
    else:
        speed = 4*event.value
        if joystick.get_button(button_mapping["R1"]):
            speed *= 2
        elif joystick.get_button(button_mapping["L1"]):
            speed *= 0.5
        unit = "cm"
        # print(speed)
        set_queue(q, "motors", c["motors"].jog, [motor_id, speed, unit])




def joystick_axis_response(joystick, event, c, q):
    if event.axis in ax_2_id(["x", "y", "z"]):
        ax_str = id_to_axis_map[event.axis]
        ax_val = event.value
        motor_motion(ax_str, ax_val)
    # if event.axis in [axis_to_id_map["x"], axis_to_id_map["y"]]:
    #     axis = id_to_axis_map[event.axis]
    #     motor_id = spraycoater_maps["axis_order"][axis]
    #     if abs(event.value) < 0.1:
    #         set_queue(q, "motors", c["motors"].stop, [motor_id])
    #         return
    #     else:
    #         speed = 4*event.value
    #         if joystick.get_button(button_mapping["R1"]):
    #             speed *= 2
    #         elif joystick.get_button(button_mapping["L1"]):
    #             speed *= 0.5
    #         unit = "cm"
    #         # print(speed)
    #         set_queue(q, "motors", c["motors"].jog, [motor_id, speed, unit])
    # elif event.axis in [axis_to_id_map["z"]]:
    #     if abs(event.value) < 0.1:
    #         return
    #     else:
    #         print(event.axis)
    #
    elif event.axis in [axis_to_id_map["L2"], axis_to_id_map["R2"]]:
        if event.value < -0.9:
            return
        axis = id_to_axis_map[event.axis]
        if axis == "L2":
            speed_val = (event.value + 1)/2
            if speed_val <= 0.5:
                set_queue(q, "cavro", c["cavro"].stop, [0])
            else:
                speed_val *= -1
                speed_in_counts = c["cavro"].get_in_counts(0, speed_val, "uL")
                set_queue(q, key, c["cavro"].set_speed, [0, None, speed_in_counts])
        if axis == "R2":
            print(event.value)
            speed_val = (event.value + 1)/2
            if speed_val <= 0.5:
                set_queue(q, "cavro", c["cavro"].stop, [0])
            else:
                speed_in_counts = c["cavro"].get_in_counts(0, speed_val, "uL")
                set_queue(q, key, c["cavro"].set_speed, [0, None, speed_in_counts])


def joystick_button_press_response(joystick, event, c, q):
    # print(event.dict, event.joy, event.button, 'pressed')
    if event.button == button_mapping["SQUARE"]:
        print("EXTEND")
        print(len(q["spraycoater"]))
        set_queue(q, "spraycoater", c["spraycoater"].nozzle.extend, [])
    elif event.button == button_mapping["X"]:
        start_spray(joystick, c["spraycoater"], q)
    elif event.button == button_mapping["L2"]:
        set_queue(q, key, c["cavro"].move_abs_counts, [0, 0])
    elif event.button == button_mapping["R2"]:
        set_queue(q, key, c["cavro"].move_abs_counts, [0, 181490])

def start_spray(joystick, c, q):
    speed = 1
    unit = "mL"
    if joystick.get_button(button_mapping["R1"]):
        speed *= 2
    elif joystick.get_button(button_mapping["L1"]):
        speed *= 0.5
    set_queue(q, "spraycoater", c.start_spray, [speed, unit])

def joystick_button_release_response(joystick, event, c, q):
    # print(event.dict, event.joy, event.button, 'released')
    if event.button == button_mapping["SQUARE"]:
        set_queue(q, "spraycoater", c["spraycoater"].nozzle.retract, [])
    elif event.button == button_mapping["X"]:
        set_queue(q, "spraycoater", c["spraycoater"].stop_spray, [])
    elif event.button == button_mapping["L2"]:
        set_queue(q, "cavro", c["cavro"].stop, [0])
    elif event.button == button_mapping["R2"]:
        set_queue(q, "cavro", c["cavro"].stop, [0])

def joystick_dpad_response(joystick, event, c, q):
    # print(event.dict, event.joy, event.hat, event.value)
    for i, val in enumerate(event.value):
        axis = dpad_order[i]
        motor_id = spraycoater_maps["axis_order"][axis]
        if val == 0:
            set_queue(q, "motors", c["motors"].stop, [motor_id])
            continue
        else:
            speed = 4*val
            if joystick.get_button(button_mapping["R1"]):
                speed *= 2
            elif joystick.get_button(button_mapping["L1"]):
                speed *= 0.5
            unit = "cm"
            set_queue(q, "motors", c["motors"].jog, [motor_id, speed, unit])
