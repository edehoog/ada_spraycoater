#Zaber imports
from zaber_motion import Library, Units
from zaber_motion.ascii import Connection, Device, Axis, Stream, DeviceSettings

# import threading
# from zaber_stage import ZaberStage


if __name__ == "__main__":
    #Store the device database info the offline use.
    Library.enable_device_db_store()

    #First thing we want to do is find and connect to all stages via serial comms.
    with Connection.open_serial_port("/dev/ttyACM0") as connection:
        device_list = connection.detect_devices()
        print("Found {} devices".format(len(device_list)))
        print("Devices:{}".format(device_list))

        device = device_list[0]

        axis = device.get_axis(1)
        # print(axis.settings.get("maxspeed"))
        axis.settings.set("maxspeed", 150000)
        # print(axis.settings.get("maxspeed"))
        axis = device.get_axis(2)
        # print(axis.settings.get("maxspeed"))
        axis.settings.set("maxspeed", 150000)
        # print(axis.settings.get("maxspeed"))

        axes = []
        for i in range(device.axis_count):
            axes.append(device.get_axis(i+1))

        for axis in axes:
            # axis.move_relative(500000, wait_until_idle=False)
            axis.move_relative(100, unit=Units.LENGTH_MILLIMETRES, wait_until_idle=False)

        for axis in axes:
            axis.wait_until_idle()

        for axis in axes:
            # axis.move_relative(-500000, wait_until_idle=False)
            axis.move_relative(-100, unit=Units.LENGTH_MILLIMETRES, wait_until_idle=False)

        for axis in axes:
            axis.wait_until_idle()

        # for axis in axes:
        #     # axis.stop()
        #     # continue
        #     # axis.move_min()
        #     print(axis.get_position())
        #     axis.move_relative(500000, wait_until_idle=False)
        #     print(axis.get_position())
        #     axis.move_relative(-500000, wait_until_idle=False)

        # axis.move_relative(-200000, wait_until_idle=True)
        # print(axis.get_position())
        # axis.stop()
    # for d in device_list:
    #     d.all_axes.home(wait_until_idle=True)
    #     print("All axes of device {} should be homing now.".format(d.device_id))
    #     d.all_axes.wait_until_idle()
    #     print("All axes of device {} have finished homing.".format(d.device_id))

    # #Find all axes associated with device 0.
    # device = device_list[0]
    # axes = []
    # for i in range(device.axis_count):
    #     axes.append(device.get_axis(i))
    # print("Start blocking movement.")
    # for axis in axes:
    #     axis.move_absolute(10, Units.LENGTH_MILLIMETRES)
    # print("Finished blocking movement, start non-blocking movement.")
    # for axis in axes:
    #     axis.move_absolute(20, Units.LENGTH_MILLIMETRES, wait_until_idle=False)
    # print("Waiting for non-blocking movement.")
    # device.all_axes.wait_until_idle()
    # print("Finished non-blocking movement.")

    #Assigning stage IDs (renumbering) will require more reading of the ASCII Protocol manual.
    #Serial port will properly close itself.
