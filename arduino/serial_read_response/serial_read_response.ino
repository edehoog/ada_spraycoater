String       in_string         =     "";        
boolean      end_input         =  false;  
int          BUFFER_SIZE       =    200;

void setup() {
  // initialize serial communication at 115200 bits per second:
    SerialUSB.begin(115200);
    while(!SerialUSB){;}
    in_string.reserve(BUFFER_SIZE);
    for(int i=22; i<=30; i++) {
      pinMode(i, OUTPUT);
      digitalWrite(i, HIGH);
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

    if (cmd == 'm') { //Set multiple states
      int states[8];
      char s1[100];
      char s2[100];
      if ( sscanf(in_string.c_str(), "+[%s][%s]", s1, s2)) {
        SerialUSB.println(s1); 
        SerialUSB.println(s2); 
      }
//      if (sscanf(in_string.c_str(), "%d,%d,%d", states[0], states[1], states[2], states[3], states[4], states[5], states[6], states[7])) {
////        for (int i = 0; i < 8; i++){
////          
////        }
////          SerialUSB.print(r, DEC);
////          SerialUSB.print(g, DEC);
////          SerialUSB.println(b, DEC);
//      }
//      char* token = strtok(in_string.c_str(), ",");
//      while (token != NULL) { 
//        SerialUSB.println(token); 
//        token = strtok(NULL, ","); 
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
