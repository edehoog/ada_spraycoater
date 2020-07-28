import serial
import io

def send_command(ser, text_wrapper, cmd_str):
    ser.write(str.encode("{}\r".format(cmd_str)))
    # text_wrapper.flush()
    # return text_wrapper.readline()
    #Try using serial.read_until?
    return ser.read_until(str.encode("\r"))

hot_plate = serial.Serial('/dev/ttyUSB0',
             baudrate=9600,
             bytesize=serial.EIGHTBITS,
             parity=serial.PARITY_NONE,
             stopbits=serial.STOPBITS_ONE,
             timeout=0.5,
             xonxoff=0,
             rtscts=0)
hot_plate_text = io.TextIOWrapper(hot_plate, newline='\r')
# ser = serial.Serial(0)  # open first serial port
# print(hot_plate.portstr)       # check which port was really used
# hot_plate.write(str.encode("v\r"))      # write a string
# hot_plate_text.flush() #wait until data is written.
# message = hot_plate_text.readline()
# print(message)
message = send_command(hot_plate, hot_plate_text, "v")
print(message)
message = send_command(hot_plate, hot_plate_text, "a")
print(message)
message = send_command(hot_plate, hot_plate_text, "e")
print(message)
message = send_command(hot_plate, hot_plate_text, "E100")
print(message)
message = send_command(hot_plate, hot_plate_text, "e")
print(message)
print(int(message.strip()) + 200)
hot_plate.close()             # close port

# a = "123"
# print("0"*(6-len(a)) + a )
