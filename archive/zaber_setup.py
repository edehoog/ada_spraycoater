from zaber_motion.ascii import Connection
from zaber_motion import Units

with Connection.open_serial_port("/dev/ttyACM0") as connection:
    device_list = connection.detect_devices()
    print(device_list)
    print("Found {} devices".format(len(device_list)))

    device = device_list[0]
    device.generic_command("set peripheralid 46044")
    # pid = device.generic_command("get peripheralid").data
    # print(f"PID: {pid}")
