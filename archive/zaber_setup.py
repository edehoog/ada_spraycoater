from zaber_motion.ascii import Connection
from zaber_motion import Units, Measurement, RotationDirection

with Connection.open_serial_port("COM5") as connection:
    device_list = connection.detect_devices()
    print(device_list)
    print("Found {} devices".format(len(device_list)))
    for device in device_list:
        # device.all_axes.home()
        num_streams = device.settings.get('stream.numstreams')
        print(f'{device}: Number of streams possible: {num_streams}')

    device = device_list[0]
    stream = device.get_stream(1)
    stream.setup_live(1,2)
    print(stream.axes)
    # circle_center_abs = (  # X,Y absolute position of circle's center
    #     Measurement(5, Units.LENGTH_CENTIMETRES),
    #     Measurement(9, Units.LENGTH_CENTIMETRES)
    # )
    # stream.circle_absolute_on([0], RotationDirection.CW, circle_center_abs[0], circle_center_abs[1])

    # stream.line_absolute(
    #     Measurement(209.0047, Units.LENGTH_MILLIMETRES))







# device = device_list[3]
    # accel = device.generic_command("get accel").data
    # print(accel) # Default was 205
    # new_accel = 75
    # accel = device.generic_command(f"set accel {new_accel}").data
    # accel = device.generic_command("get accel").data
    # print(accel)


    # device = device_list[0]
    # device.generic_command("set peripheralid 46044")
    # pid = device.generic_command("get peripheralid").data
    # print(f"PID: {pid}")
