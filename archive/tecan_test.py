from ftdi_serial import Serial
from north_devices.pumps.tecan_cavro import TecanCavro
import time

serial = Serial(baudrate=9600, device_serial="FT4W8FXX")  # Cavro pumps default to 9600
# cavro = TecanCavro(serial, address=0, syringe_volume_ml=1000, counts_per_stroke=181490)
cavro = TecanCavro(serial, address=0, syringe_volume_ml=12500, counts_per_stroke=181490, total_valve_positions=6)
cavro.configure_pump(7) # See Centris manual for valve codes.
# cavro = TecanCavro(serial, address=0, syringe_volume_ml=1000)

print("Homing")
time.sleep(2)
cavro.command_request('Z', batch=False)+

# cavro.command_request('Z', batch=False)
# cavro.home()
# cavro.command_request('W', batch=False)
# cavro.command_request('Z', batch=False)
cavro.wait_for_ready()
# TecanCavro.home_all()  # Homes all TecanCavro pump instances
# cavro.home()

# you can change valve positions with `move_valve`
print("Switch valve")
cavro.switch_valve(1)  # moves valve to port 1
print(cavro.command_request('?20').decode("utf-8"))
cavro.switch_valve(2)  # moves valve to port 1
print(cavro.command_request('?20').decode("utf-8"))
cavro.switch_valve(3)  # moves valve to port 1
print(cavro.command_request('?20').decode("utf-8"))
cavro.switch_valve(4)  # moves valve to port 1
print(cavro.command_request('?20').decode("utf-8"))
cavro.switch_valve(5)  # moves valve to port 1
print(cavro.command_request('?20').decode("utf-8"))
cavro.switch_valve(6)  # moves valve to port 1
print(cavro.command_request('?20').decode("utf-8"))
# cavro.switch_valve(2)  # moves valve to port 1
# you can perform absolute and relative moves in counts or mL, with optional velocity
# cavro.command_request('A', [20000], batch=False)
# cavro.move_absolute_counts(500)

print("Move 500 ml")
cavro.move_absolute_ml(500, velocity_counts=50000)
cavro.wait_for_ready()
cavro.move_absolute_ml(0, velocity_counts=50000)
# cavro.move_relative_counts(100, velocity_counts=500)
# cavro.move_relative_ml(500)

# you can change valve positions with `move_valve`
cavro.switch_valve(1)  # moves valve to port 1

print("Dispense 100 ml")
# there is also a higher-level dispense method that pumps from a port to a port
cavro.dispense_ml(500, from_port=1, to_port=4, velocity_counts=50000)

# you can also batch a series of commands to be sent at once

print("Start batch")
cavro.start_batch()
cavro.switch_valve(1)
cavro.move_absolute_ml(500, velocity_counts=50000)
cavro.switch_valve(4)
cavro.move_absolute_ml(0, velocity_counts=50000)
cavro.execute()  # you can use the `broadcast=True` flag to execute batch commands for all pumps at once

# there is also a basic loop command that can be used in a batch command
print("Start loop:")
cavro.loop_start()
cavro.switch_valve(1)
cavro.move_absolute_ml(500, velocity_counts=50000)
cavro.switch_valve(4)
cavro.move_absolute_ml(0, velocity_counts=50000)
cavro.loop_end(5)  # loop 10 times

cavro.execute()

# # multiple cavro instances can share the same serial connection if they are on a network
# network = Serial(baudrate=9600)
# cavro1 = TecanCavro(network, 0)
# cavro2 = TecanCavro(network, 1)
#
# # you can send batch commands to multiple cavros then execture them simultaneously
# cavro1.start_batch()
# cavro1.move_relative_ml(100)
#
# cavro2.start_batch()
# cavro2.move_absolute_ml(100)
#
# TecanCavro.broadcast_execute(cavro1, cavro2)  # this will broadcast to all pumps if none given
