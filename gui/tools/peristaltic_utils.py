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

key = "peristaltic"

def set_rate_button_response(channel, c, q):
    """
    Sets the RPM rate of the channel.
    """
    set_queue(q, key, c.set_channel_rpm, [channel.id, float(channel.rate_le.text())])

def start_button_response(channel, c, q):
    """
    Start pumping on given channel.
    """
    set_queue(q, key, c.start, [channel.id])

def stop_button_response(channel, c, q):
    """
    Stop pumping on given channel.
    """
    set_queue(q, key, c.stop, [channel.id])

def direction_button_response(channel, c, q):
    """
    Sets direction of pumping action.
    """
    set_queue(q, key, c.set_channel_direction, [channel.id, channel.is_clockwise()])

def start_all_button_response(c, q):
    """
    Starts all channels at once.
    """
    set_queue(q, key, c.start_all, [])

def stop_all_button_response(c, q):
    """
    Stops all channels at once.
    """
    set_queue(q, key, c.stop_all, [])

def mode_button_response(channel, c, q):
    """
    Changes the operating mode of the channel.
    """
    set_queue(q, key, c.set_channel_mode, [channel.id, channel.mode_combo_box.currentText()])

def volume_button_response(channel, c, q):
    """
    Sets the dispensing volume for the channel.
    """
    set_queue(q, key, c.set_channel_volume, \
             [channel.id, float(channel.volume_le.text()), channel.volume_combo_box.currentText()])

def time_button_response(channel, c, q):
    """
    Sets the dispensing time for the channel.
    """
    set_queue(q, key, c.set_channel_time, \
             [channel.id, float(channel.time_le.text()), channel.time_combo_box.currentText()])

def pause_button_response(channel, c, q):
    """
    Sets the pause time for the channel, used when operating mode is either Volume+Pause or Time+Pause
    """
    set_queue(q, key, c.set_channel_pause, \
             [channel.id, float(channel.pause_le.text()), channel.pause_combo_box.currentText()])

def cycles_button_response(channel, c, q):
    """
    Sets the number of repeat cycles for the channel, used with either Volume+Pause or Time+Pause
    """
    set_queue(q, key, c.set_channel_cycles, \
             [channel.id, int(channel.cycles_le.text())])

def set_all_button_response(w, c, q):
    """
    Activates all set buttons on the widget.
    """
    set_queue(q, key, w.set_all, [None])
