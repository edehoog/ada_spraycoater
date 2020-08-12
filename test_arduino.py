import serial
import time

arduino = serial.Serial("COM8",
                        baudrate=115200,
                        bytesize=serial.EIGHTBITS,
                        parity=serial.PARITY_NONE,
                        stopbits=serial.STOPBITS_ONE,
                        timeout=1,
                        xonxoff=0,
                        rtscts=0)

for _ in range(3):
    arduino.write(str.encode("c22\n"))

    message = arduino.read_until(str.encode("\n"))
    print(message)
    time.sleep(1)

    arduino.write(str.encode("s22\n"))

    message = arduino.read_until(str.encode("\n"))
    print(message)

    time.sleep(1)
