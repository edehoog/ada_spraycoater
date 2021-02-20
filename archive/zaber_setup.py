from zaber_motion.ascii import Connection
from zaber_motion import Units

with Connection.open_serial_port("COM13") as connection:
    device_list = connection.detect_devices()
    print(device_list)
    print("Found {} devices".format(len(device_list)))
    device = device_list[3]
    accel = device.generic_command("get accel").data
    print(accel) # Default was 205
    new_accel = 75
    accel = device.generic_command(f"set accel {new_accel}").data
    accel = device.generic_command("get accel").data
    print(accel)


    # device = device_list[0]
    # device.generic_command("set peripheralid 46044")
    # pid = device.generic_command("get peripheralid").data
    # print(f"PID: {pid}")
