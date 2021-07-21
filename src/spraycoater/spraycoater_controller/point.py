import numpy as np

# from src.spraycoater.tools import create_generic_sample

# import .dicts_lists.spraycoater_maps as spraycoater_maps
# from .dicts_lists import
# from .dicts_lists import spraycoater_maps
try:
    # import src.spraycoater.spraycoater_controller.dicts_lists.spraycoater_maps
    from src.spraycoater.spraycoater_controller.dicts_lists import spraycoater_maps
except ModuleNotFoundError as e:
    from spraycoater.spraycoater_controller.dicts_lists import spraycoater_maps
import copy

convert_to_meter = {
    "nm": 1E-9,
    "um": 1E-6,
    "mm": 1E-3,
    "cm": 1E-2,
    "m": 1
}

convert_from_meter = {
    "nm": 1E9,
    "um": 1E6,
    "mm": 1E3,
    "cm": 1E2,
    "m": 1
}

class Point:
    def __init__(self, in_point=None, units=None):
        self.p = {"x": 0,
                  "y": 0,
                  "z": 0,
                  "z1": 0,
                  "z2": 0}
        self.units = "mm"
        # Set all the given components to the input component.
        if isinstance(in_point, (Point, NozzlePoint)):
            self.p = copy.deepcopy(in_point.p)
            self.units = copy.deepcopy(in_point.units)
            return
        if in_point:
            for key in in_point:
                if key in self.p:
                    self.p[key] += in_point[key]
        if units is None:
            # No explicit unit provided, check dictionary for units.
            if in_point is not None and "units" in in_point:
                self.units = copy.deepcopy(in_point["units"])
        else:
            self.units = units

    def in_meters(self):
        new_point = Point()
        for key in self.p:
            new_point.p[key] = self.p[key] * convert_to_meter[self.units]
        new_point.units = "m"
        return new_point

    def in_units(self, units="mm"):
        new_point = Point()
        for key in self.p:
            new_point.p[key] = self.p[key] * convert_to_meter[self.units] * convert_from_meter[units]
        new_point.units = units
        return new_point

    def magnitude_in_meters(self):
        return np.sqrt(sum([val**2 for val in self.in_meters().p.values()]))

    def __eq__(self, other):
        # print(self, other)
        if type(other) is type(self):
            return self.__dict__ == other.__dict__
        return False

    def __mul__(self, other):
        new_point = Point()
        for key in self.p:
            new_point.p[key] = self.p[key] * other
        new_point.units = self.units
        return new_point

    def __truediv__(self, other):
        new_point = Point()
        for key in self.p:
            new_point.p[key] = self.p[key] / other
        new_point.units = self.units
        return new_point

    def __rmul__(self, other):
        return self.__mul__(other)

    def __add__(self, other):
        new_point = Point()
        p0 = self.in_meters()
        p1 = other.in_meters()
        for key in self.p:
            new_point.p[key] = p0.p[key] + p1.p[key]
        new_point.units = self.units
        new_point = new_point * convert_from_meter[self.units]
        return new_point

    def __sub__(self, other):
        new_point = Point()
        p0 = self.in_meters()
        p1 = other.in_meters()
        for key in self.p:
            new_point.p[key] = p0.p[key] - p1.p[key]
        new_point.units = self.units
        new_point = new_point*convert_from_meter[self.units]
        return new_point

    def __repr__(self):
        return self.__str__()

    def __str__(self):
        return f"Point: {str(self.p)}, Units: {str(self.units)}"

    def __neg__(self):
        return -1*self

    # Convenience functions for accessing components.
    def __getitem__(self, key):
        return self.p[key]

    @property
    def x(self):
        return self.p["x"]

    @property
    def y(self):
        return self.p["y"]

    @property
    def z(self):
        return self.p["z"]

    @property
    def z1(self):
        return self.p["z1"]

    @property
    def z2(self):
        return self.p["z2"]

class NozzlePoint(Point):
    """
    A xyz-only implementation of Point to obfuscate motor details from the user.
    """
    def __init__(self, in_point=None, units=None):
        Point.__init__(self, in_point=in_point, units=units)
        if "z2" in self.p:
            self.p["z"] += self.p["z2"]
        # Remove Z1, Z2 axis.
        self._unused_keys = ["z1", "z2"]
        self._strip_unused_keys()

    def _strip_unused_keys(self):
        for key in self._unused_keys:
            if key in self.p:
                self.p.pop(key)

    def in_meters(self):
        new_point = Point.in_meters(self)
        return NozzlePoint(new_point)

    def in_units(self, units="mm"):
        new_point = Point.in_units(self, units)
        return NozzlePoint(new_point)

    def as_point(self):
        limits = spraycoater_maps["max_limits_mm"]
        dir_coeff = spraycoater_maps["coord_direction"]
        new_point = Point(in_point=self.in_units("mm"))
        if dir_coeff["z"]*new_point.z > limits["z"]:
            # Z component is farther than the allowed limit.
            # Set the Z component to its limit, and z2 to the remainder.
            new_point.p["z2"] = new_point.z - dir_coeff["z"]*limits["z"]
            new_point.p["z"] = dir_coeff["z"]*limits["z"]
        else:
            new_point.p["z2"] = 0
        return new_point

    def __mul__(self, other):
        new_point = Point.__mul__(self, other)
        return NozzlePoint(new_point)

    def __truediv__(self, other):
        new_point = Point.__truediv__(self, other)
        return NozzlePoint(new_point)

    def __rmul__(self, other):
        new_point = Point.__rmul__(self, other)
        return NozzlePoint(new_point)

    def __add__(self, other):
        new_point = Point.__add__(self, other)
        return NozzlePoint(new_point)

    def __sub__(self, other):
        new_point = Point.__sub__(self, other)
        return NozzlePoint(new_point)

    def __str__(self):
        return f"NozzlePoint: {str(self.p)}, Units: {str(self.units)}"

if __name__ == "__main__":
    a = Point({"x": 20, "y": -50}, "cm")
    print(a)
    b = Point({"x": -10, "y": -20}, "mm")
    print(b)
    print(a + b)
    print(a - b)
    print(2*a)
    print(a*2)
    print(a*0 + b)
    # print(a+5)
    print(-a)
    print(a.magnitude_in_meters())
    a = Point({"x": 20, "y": -50, "z": -70}, "mm")
    c = Point({"x": 20, "y": -50, "z": -70}, "mm")
    print(a.__dict__)
    print(a==a)
    print(a==b)
    print(a==c)
    _l = [Point({"x": 20, "y": -50, "z": -70}, "mm")]
    print(a in _l)