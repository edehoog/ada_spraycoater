import time
from src.spraycoater.spraycoater_controller.point import Point, NozzlePoint
from src.spraycoater.spraycoater_controller.create_geometry import circle
from zaber_motion import Units, Measurement
import numpy as np
import matplotlib.pyplot as plt


home = Point({"x": 0, "y": 0, "z": 0, "z1": 0, "z2": 0}, "mm")
def spray_script(SCController):
    noz = SCController.nozzle
    noz.home(wait_until_idle=True)

    motor = noz.motors
    motor.create_streams_and_buffers()

    x_translate = 100
    y_translate = -100
    num_vertices = 100
    speed = 20
    r = 50 # in mm


    # theta = np.linspace(0, 2*np.pi, num_vertices+1, endpoint=True)
    # x = r*np.cos(theta)
    # y = r*np.sin(theta)
    # x += x_translate
    # y += y_translate
    # # plt.plot(x, y)
    # # plt.show()
    #
    # points = np.array((x, y)).T

    circle_trajectory = circle(center=[x_translate,y_translate],radius=r,num_vertices=num_vertices)

    # noz.prepare_trajectory(points, speed)
    noz.prepare_trajectory(circle_trajectory, speed)
    d = NozzlePoint({"z": -40}, "mm")
    noz.move_by(d)


    noz.start_trajectory()
    print("after starting trajectory")
    xs = []
    ys = []
    while noz.motors.is_busy_any():
        p = noz.get_current_point()
        xs.append(p.x)
        ys.append(p.y)
    # plt.plot(x, y, label="Planned")
    plt.plot(xs, ys, label="Actual")
    plt.legend()
    plt.show()