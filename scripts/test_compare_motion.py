import time
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint
from zaber_motion import Units, Measurement
import numpy as np
import matplotlib.pyplot as plt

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

    device_list = noz.motors.connection.detect_devices()

    print(device_list)

    motor = noz.motors
    motor.create_streams_and_buffers()
    # motor.streams["x"].wait(80, Units.TIME_MILLISECONDS)
    # motor.set_speed_stream([50, 50])
    # motor.move_relative_stream([100,100])
    # motor.streams["x"].wait(1500, Units.TIME_MILLISECONDS)
    # motor.streams["y"].wait(1500, Units.TIME_MILLISECONDS)
    # motor.set_speed_stream([5, 5])
    # motor.move_relative_stream([-20,-20])
    # motor.set_speed_stream([50, 50])
    # motor.move_absolute_stream([0, 0])
    # motor.start_stream_movements()
    x_translate = 100
    y_translate = -100
    num_vertices = 100
    speed = 20
    r = 50 # in mm


    theta = np.linspace(0, 2*np.pi, num_vertices+1, endpoint=True)
    x = r*np.cos(theta)
    y = r*np.sin(theta)
    x += x_translate
    y += y_translate
    # plt.plot(x, y)
    # plt.show()


    # # for i in range(50):
    # motor.set_speed_stream([50, 50])
    # motor.move_relative_stream([0,100])
    # motor.streams["x"].wait(1500, Units.TIME_MILLISECONDS)
    # motor.streams["y"].wait(1500, Units.TIME_MILLISECONDS)
    # motor.set_speed_stream([5, 5])
    # motor.move_relative_stream([-20,-20])
    # motor.set_speed_stream([50, 50])
    # motor.move_absolute_stream([0, 0])

    # print(zip(x, y))

    points = np.array((x, y)).T
    noz.prepare_trajectory(points, speed)
    # for i, point in enumerate(points):
    #     # motor.set_speed_stream([5, 5])
    #     # skip the first item
    #     if i > 0:
    #         # Get the unit vector from previous point to here.
    #         vector = point - points[i-1]
    #         # print(vector)
    #         unit_vector = vector/np.linalg.norm(vector)
    #         # scale the unit vector by the velocity to obtain constant speed.
    #         unit_vel = unit_vector*speed
    #         # Change the speed of the motors by the absolute value of the unit_velocity vector.
    #         motor.set_speed_stream([np.abs(unit_vel[0]), np.abs(unit_vel[1])])
    #         # add the point in question to the stream
    #         motor.move_absolute_stream(point)
    # Move to starting location
    # first_point = NozzlePoint({"x": x[0], "y": y[0]}, "mm")
    # noz.move_to(first_point, wait_until_idle=True)

    # Start the circle?
    # motor.start_stream_movements()
    noz.start_trajectory()
