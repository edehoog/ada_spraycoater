import numpy as np
from .point import NozzlePoint

def circle(center=NozzlePoint, # in mm
           radius=1, #in mm
           num_vertices=100):
    theta = np.linspace(0, 2*np.pi, num_vertices+1, endpoint=True)
    x = radius*np.cos(theta)
    y = radius*np.sin(theta)
    x += center.x
    y += center.y

    return np.array((x, y)).T
