// I2C scanner by Nick Gammon.  Thanks Nick.

#include <Wire.h>

void setup() {
  SerialUSB.begin (115200);

  // Leonardo: wait for serial port to connect
  while (!SerialUSB)
    {
    }

  SerialUSB.println ();
  SerialUSB.println ("I2C scanner. Scanning ...");
  byte count = 0;

  Wire.begin();
  delay(500);
  for (byte i = 1; i < 120; i++)
  {
    Wire.beginTransmission (i);
    if (Wire.endTransmission () == 0)
      {
      SerialUSB.print ("Found address: ");
      SerialUSB.print (i, DEC);
      SerialUSB.print (" (0x");
      SerialUSB.print (i, HEX);
      SerialUSB.println (")");
      count++;
      delay (1);  // maybe unneeded?
      } // end of good response
  } // end of for loop
  SerialUSB.println ("Done.");
  SerialUSB.print ("Found ");
  SerialUSB.print (count, DEC);
  SerialUSB.println (" device(s).");
}  // end of setup

void loop() {}
