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

def pwm_set_button_response(p, w, c, q):
    """
    Sets a PWM pin based on the line edit.
    """
    pwm_val = float(p.pwm_le.text())
    pwm_val = int(pwm_val/100*255)    # Convert % to 0-255 range.
    pwm_val = min(pwm_val, 255)
    pwm_val = max(pwm_val, 0)
    print(p.id, pwm_val)
    if p.id == 0:
        set_queue(q, key, c.set_PWM0, [pwm_val])
    elif p.id == 1:
        set_queue(q, key, c.set_PWM1, [pwm_val])
    # r.update_status_label()
    # if r.status_label.text() == "High":
    #     set_queue(q, key, c.set_high, [r.id])
    # else:
    #     set_queue(q, key, c.set_low, [r.id])

                # p.set_push_btn.clicked.connect(lambda dummy, p=p, w=w, c=c, q=q: \
                #                                 arduino_utils.pwm_set_button_response(p, w, c, q))
