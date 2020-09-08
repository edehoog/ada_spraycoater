#include <Wire.h>
String       in_string         =     "";        
boolean      end_input         =  false;  
int          BUFFER_SIZE       =    200;
int          relay_pins[8]     =     {};
void setup() {
  // initialize serial communication at 115200 bits per second:
    SerialUSB.begin(115200);
    while(!SerialUSB){;}
    in_string.reserve(BUFFER_SIZE);
    int j = 0;
    for(int i=22; i<30; i++) {
      relay_pins[j] = i;
      pinMode(i, OUTPUT);
      digitalWrite(i, HIGH);
      j++;
   }
   //humidifier
   Wire.begin();
   
  
}

void loop() {
  serial_event(); // Check for messages coming in from serial port

  Wire.beginTransmission(40);
  Wire.write(0);
  Wire.endTransmission();

  delay(500);

  Wire.beginTransmission(40);
  Wire.write(1);
  Wire.endTransmission();
  
  delay(500);
  Wire.requestFrom(40, 2, true);
  while (Wire.available()) { // slave may send less than requested
    char c = Wire.read(); // receive a byte as character
    SerialUSB.print(c);         // print the character
  }
  SerialUSB.println("");         // print the character

  delay(500);
  if(end_input){ // If a complete message has been found...

    long numerical_val = 0;
    char* p_end;
    
    char cmd = in_string[0]; // Save the command character.
    in_string[0] = '+'; // Essentially clear the command character from the obtained string.  

    if (cmd == 's'){ // Set the digital pin output to HIGH.
      numerical_val = strtol( in_string.c_str(), &p_end, 10);
      SerialUSB.print("Set HIGH: ");
      SerialUSB.println(numerical_val, DEC);
      digitalWrite(numerical_val, HIGH);
    }

    if (cmd == 'c'){ // Clear the digital pin output to HIGH.
      numerical_val = strtol( in_string.c_str(), &p_end, 10);
      SerialUSB.print("Set LOW: ");
      SerialUSB.println(numerical_val, DEC);
      digitalWrite(numerical_val, LOW);
    }

    if (cmd == 'm') { //Set multiple states
      int states[8] = {};
      if ( sscanf(in_string.c_str(), "+[%d,%d,%d,%d,%d,%d,%d,%d]\n", &states[0], &states[1], &states[2], &states[3], &states[4], &states[5], &states[6], &states[7])) {
        SerialUSB.print("Setting to:");
        for (int i=0; i<8; i++){
          SerialUSB.print(states[i]);
          SerialUSB.print(",");
          digitalWrite(relay_pins[i], states[i]);
        }
      SerialUSB.println("");
      }
    }

    if (cmd == 'p'){ // Ping
      SerialUSB.println("Arduino is active and listening.");
    }
    
    in_string = ""; // Clear the message buffer
    end_input = false; // Reset the flag
  }
  delay(100);        // delay in between reads for stability
}

void serial_event() {
  while (SerialUSB.available()) {
    char in_char = (char)SerialUSB.read();
    in_string += in_char; // Add the character to the string message.
    if (in_char == '\n') {
      end_input= true; // Flag saying that the message is ready.
    }
  }
}
