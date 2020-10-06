#include <Wire.h>
String       in_string         =     "";        
boolean      end_input         =  false;  
int          BUFFER_SIZE       =    200;
int          relay_pins[8]     =     {};
float        humidity          =      0;
float        temperatureC      =      0;
 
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
}
void loop() {
  
  serial_event(); // Check for messages coming in from serial port  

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

    if (cmd == 'd'){ //Write to DAC0.
      numerical_val = strtol( in_string.c_str(), &p_end, 10);
      SerialUSB.print("Set DAC0 to: ");
      SerialUSB.println(numerical_val, DEC);
      analogWrite(DAC0, numerical_val);
    }

    if (cmd == 'e'){ //Write to DAC1.
      numerical_val = strtol( in_string.c_str(), &p_end, 10);
      SerialUSB.print("Set DAC1 to: ");
      SerialUSB.println(numerical_val, DEC);
      analogWrite(DAC1, numerical_val);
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
