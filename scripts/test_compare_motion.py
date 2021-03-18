import time
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint
from zaber_motion import Units, Measurement

home = Point({"x": 0, "y": 0, "z": 0, "z1": 0, "z2": 0}, "mm")

def create_streams_and_buffers(device_list):
    x_device = device_list[1]
    x_stream = x_device.get_stream(1)
    x_stream.disable()

    x_stream_buffer = x_device.get_stream_buffer(1)
    x_stream_buffer.erase()

    time.sleep(0.1)
    x_stream.setup_store(x_stream_buffer, 1)

    y_device = device_list[3]
    y_stream = y_device.get_stream(1)
    y_stream.disable()

    y_stream_buffer = y_device.get_stream_buffer(1)
    y_stream_buffer.erase()

    time.sleep(0.1)
    y_stream.setup_store(y_stream_buffer, 1)

    return x_stream, x_stream_buffer, y_stream, y_stream_buffer

def start_stream_movements(x_stream, x_stream_buffer, y_stream, y_stream_buffer):
    content = x_stream_buffer.get_content()
    print(content)
    x_stream.disable()
    x_stream.setup_live(1)
    content = y_stream_buffer.get_content()
    print(content)
    y_stream.disable()
    y_stream.setup_live(1)
    _t = time.time()
    x_stream.call(x_stream_buffer)
    print(time.time() - _t)
    y_stream.call(y_stream_buffer)
    x_stream.wait_until_idle()
    y_stream.wait_until_idle()

def line_relative(x_stream, y_stream, point):
    x_stream.line_relative(Measurement(point[0], Units.LENGTH_MILLIMETRES))
    y_stream.line_relative(Measurement(point[1], Units.LENGTH_MILLIMETRES))

def line_absolute(x_stream, y_stream, point):
    x_stream.line_absolute(Measurement(point[0], Units.LENGTH_MILLIMETRES))
    y_stream.line_absolute(Measurement(point[1], Units.LENGTH_MILLIMETRES))

def spray_script(SCController):
    noz = SCController.nozzle
    noz.home(wait_until_idle=True)

    # d = NozzlePoint({"x": 20, "y": -20}, "mm")
    # noz.move_by(d, wait_until_idle=True)
    # noz.move_by(d, wait_until_idle=True)
    # noz.move_by(d, wait_until_idle=True)
    #
    # noz.move_to(home)

    device_list = noz.motors.connection.detect_devices()

    print(device_list)

    motor = noz.motors
    motor.create_streams_and_buffers()
    # motor.streams["x"].wait(120, Units.TIME_MILLISECONDS)
    motor.set_speed_stream([50, 50])
    motor.move_relative_stream([20,20])
    motor.set_speed_stream([5, 5])
    motor.move_relative_stream([20,20])
    motor.set_speed_stream([50, 50])
    motor.move_absolute_stream([0, 0])

    motor.start_stream_movements()
    # for i in range(2):
    #     x_stream, x_stream_buffer, y_stream, y_stream_buffer = create_streams_and_buffers(device_list)
    #
    #     x_stream.wait(120, Units.TIME_MILLISECONDS)
    #
    #     line_relative(x_stream, y_stream, [20, 20])
    #     line_relative(x_stream, y_stream, [20, 20])
    #     x_stream.set_max_speed(0.5, Units.VELOCITY_CENTIMETRES_PER_SECOND)
    #     y_stream.set_max_speed(0.5, Units.VELOCITY_CENTIMETRES_PER_SECOND)
    #     line_relative(x_stream, y_stream, [20, 20])
    #     x_stream.set_max_speed(5, Units.VELOCITY_CENTIMETRES_PER_SECOND)
    #     y_stream.set_max_speed(5, Units.VELOCITY_CENTIMETRES_PER_SECOND)
    #     line_absolute(x_stream, y_stream, [0, 0])
    #
    #     start_stream_movements(x_stream, x_stream_buffer, y_stream, y_stream_buffer)



    # noz.move_to(home)
