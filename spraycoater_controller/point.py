
class Point():

    def __init__(self, in_point=None):
        self.p = {"x": 0,
                  "y": 0,
                  "z": 0,
                  "z1": 0,
                  "z2": 0}
        if in_point:
            for key in in_point:
                self.p[key] += in_point[key]

    #define basic math operations with these points.
    def __add__(self, other):
        new_point = Point()
        for key in self.p:
            new_point.p[key] = self.p[key] + other.p[key]
        return new_point

    def __sub__(self, other):
        new_point = Point()
        for key in self.p:
            new_point.p[key] = self.p[key] - other.p[key]
        return new_point

    def __repr__(self):
        return self.p

    def __str__(self):
        return str(self.p)

    #Convenience functions for accessing components.
    def __getitem__(self, key):
        return self.p[key]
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
    a = Point({"x": 20, "y": -50})
    print(a)
    b = Point({"x": -10, "y": -20})
    print(b)
    print(a + b)
    print(a - b)