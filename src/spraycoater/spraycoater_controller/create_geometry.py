import numpy as np

def circle(center=[0,0], # in mm
           radius=1, #in mm
           num_vertices=100):
    theta = np.linspace(0, 2*np.pi, num_vertices+1, endpoint=True)
    x = radius*np.cos(theta)
    y = radius*np.sin(theta)
    x += center[0]
    y += center[1]

    return np.array((x, y)).T
