import numpy as np
from src.spraycoater.spraycoater_controller import generator_power_map
from scipy import interpolate
import matplotlib.pyplot as plt

x = generator_power_map["%"]
y = generator_power_map["w"]
print(x, y)
# cs = interpolate.CubicSpline(x, y)
interp = interpolate.interp1d(x, y, fill_value="extrapolate")
plt.plot(x, y, color='k', marker="x")
# plt.plot(x, cs(x), color='r')
plt.plot(x, interp(x), color='r')

plt.show()
x_value = np.interp(0.3, interp(x), x)
print(x_value)
x_value = np.interp(0.6, interp(x), x)
print(x_value)
x_value = np.interp(0.5, interp(x), x)
print(x_value)
