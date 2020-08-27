import serial
import time

def add(a, b, c):
    print(a, b, c)

add(*["111"])

peristaltic = serial.Serial("COM4",
             baudrate=9600,
             bytesize=serial.EIGHTBITS,
             parity=serial.PARITY_NONE,
             stopbits=serial.STOPBITS_ONE,
             timeout=0.3,
             xonxoff=0,
             rtscts=0)


peristaltic.write(str.encode("@1\r"))
message = peristaltic.read_until(str.encode("\n"))
print(message)
time.sleep(0.5)

peristaltic.write(str.encode("1~0\r"))
peristaltic.flushInput()
message = peristaltic.read_until(str.encode("\n"))
print(message)
time.sleep(0.5)

peristaltic.write(str.encode("1S000010\r\n"))
message = peristaltic.read_until(str.encode("\n"))
peristaltic.flushInput()
print(message)
time.sleep(0.5)

peristaltic.write(str.encode("1S011000\r\n"))
message = peristaltic.read_until(str.encode("\n"))
peristaltic.flushInput()
print(message)
time.sleep(0.5)


peristaltic.write(str.encode("1H\r"))
peristaltic.flushInput()
message = peristaltic.read_until(str.encode("\n"))
print(message)


peristaltic.write(str.encode("1xe\r"))
peristaltic.flushInput()
message = peristaltic.read_until(str.encode("\n"))
print(message)

# peristaltic.write(str.encode("1xS\r"))
# message = peristaltic.read_until(str.encode("\n"))
# print(message)
#
# peristaltic.write(str.encode("1xE0\r"))
# message = peristaltic.read_until(str.encode("\n"))
# # print(message)
#
#
# peristaltic.write(str.encode("1~1\r"))
# message = peristaltic.read_until(str.encode("\n"))
#
# # peristaltic.write(str.encode("1H\r"))
# # message = peristaltic.read_until(str.encode("\n"))
# # print(message)
# #
# # peristaltic.write(str.encode("2L\r"))
# # message = peristaltic.read_until(str.encode("\n"))
# # print(message)
# #
# # peristaltic.write(str.encode("2xf50\r"))
# # message = peristaltic.read_until(str.encode("\n"))
# # print(message)
#
# peristaltic.write(str.encode("3L\r\n"))
# message = peristaltic.read_until(str.encode("\n"))
# print(message)
#
# peristaltic.write(str.encode("3S010000\r\n"))
# message = peristaltic.read_until(str.encode("\n"))
# print(message)
#
# peristaltic.write(str.encode("3xD\r\n"))
# message = peristaltic.read_until(str.encode("\n"))
# print(message)
#
# peristaltic.write(str.encode("3I\r\n"))
# message = peristaltic.read_until(str.encode("\n"))
# print(message)
#
# peristaltic.write(str.encode("3S\r\n"))
# message = peristaltic.read_until(str.encode("\n"))
# print(message)
#
# peristaltic.write(str.encode("2E\r\n"))
# message = peristaltic.read_until(str.encode("\n"))
# print(message)
#
# peristaltic.write(str.encode("3E\r\n"))
# message = peristaltic.read_until(str.encode("\n"))
# print(message)
#
# time.sleep(1)
# peristaltic.write(str.encode("3H\r\n"))
# message = peristaltic.read_until(str.encode("\n"))
# print(message)
#
# peristaltic.write(str.encode("3S\r\n"))
# message = peristaltic.read_until(str.encode("\n"))
# print(message)
#
# peristaltic.write(str.encode("2E\r\n"))
# message = peristaltic.read_until(str.encode("\n"))
# print(message)
#
# peristaltic.write(str.encode("3E\r\n"))
# message = peristaltic.read_until(str.encode("\n"))
# print(message)
#
# peristaltic.write(str.encode("3:\r\n"))
# message = peristaltic.read_until(str.encode("\n"))
# print(message)

#
# peristaltic.write(str.encode("3xf\r\n"))
# message = peristaltic.read_until(str.encode("\n"))
# print(message)
#
# # peristaltic.write(str.encode("2H\r"))
# # message = peristaltic.read_until(str.encode("\n"))
# # print(message)
#
#
# peristaltic.write(str.encode("3H\r\n"))
# message = peristaltic.read_until(str.encode("\n"))
# print(message)

# peristaltic.write(str.encode("4H\r"))
# message = peristaltic.read_until(str.encode("\n"))
# print(message)



peristaltic.close()