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


def set_unit_hot_plate(w, c, q) -> None:
    unit = w["hot_plate"].unit_combo_box.currentText()
    #Hot plate takes the "C" or "F" to change units.
    #Use the first letter of the chosen option
    set_queue(q=q,
              key="hot_plate",
              func=c.set_temp_units,
              arg=[unit[0]])

def set_target_temp(w, c, q, temp=None) -> None:
    if temp is None:
        temp = w["hot_plate"].set_target_temp_le.text()
    elif temp == "":
        temp = 0
    temp = str(temp).zfill(3) #hot plate takes 3 digit temp
    set_queue(q=q,
              key="hot_plate",
              func=c.set_target_temperature,
              arg=[temp])

def set_target_ramp(w, c, q) -> None:
    ramp = w["hot_plate"].set_target_ramp_le.text()
    if ramp == "":
        ramp = 0
    ramp = ramp.zfill(3)
    set_queue(q=q,
              key="hot_plate",
              func=c.set_target_ramp,
              arg=[ramp])

def set_timer(w, c, q, time=None) -> None:
    if time is None:
        time = w["hot_plate"].set_timer_le.text()
    elif time == "":
        time = 0
    time = str(time).zfill(6)
    if int(time[-2:]) <= 59:
        set_queue(q=q,
                  key="hot_plate",
                  func=c.set_timer,
                  arg=[time])
    else:
        print("Time must be in format HHMMSS, SS < 60.")

def stop_hot_plate(w, c, q) -> None:
    set_timer(w, c, q, time=0)
    set_target_temp(w, c, q, temp=0)

def set_all(w, c, q) -> None:
    set_unit_hot_plate(w, c, q)
    set_target_temp(w, c, q)
    set_target_ramp(w, c, q)
    set_timer(w, c, q)
