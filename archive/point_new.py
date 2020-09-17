import numpy as np
from numpy.lib import recfunctions as rfn

dtype_dict = { "names": ["x", "y", "z", "z1", "z2"],
             "formats": ["f8", "f8", "f8", "f8","f8"] }

class Point(np.array):
    def __init__(self, in_point=None, units=None):
        np.array.__init__([(0, 0, 0, 0, 0)], dtype=dtype_dict)
        # self.p = np.array([(0, 0, 0, 0, 0)], dtype=dtype_dict)
        if in_point:
            for key in in_point:
                self[key] += in_point[key]
        self.units = "mm"
        if units:
            self.units = units

    def __repr__(self):
        return self.p

    def __str__(self):
        return str(self.p) + ", " + self.units

    #Convenience functions for accessing components.
    # def __getitem__(self, key):
    #     return self.p[key]
    def x(self):
        return self.p["x"]
    def y(self):
        return self.p["y"]
    def z(self):
        return self.p["z"]
    def z1(self):
        return self.p["z1"]
    def z2(self):
        return self.p["z2"]


if __name__ == "__main__":
    p = Point()
    print(p)
    p = Point({"x": 1, "z2": 50}, "m")
    print(p)
    # print(p.p)

    # p = np.array([(1, 3, 27.0)],
    #              dtype=[('x', 'f8'), ('y', 'f8'), ('z', 'f8')])
    # print(p)
    # print(p["x"])
