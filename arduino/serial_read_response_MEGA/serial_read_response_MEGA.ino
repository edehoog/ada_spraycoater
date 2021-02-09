#include <Wire.h>
String       in_string         =     "";
boolean      end_input         =  false;
int          BUFFER_SIZE       =    200;
int          relay_pins[8]     =     {};
float        humidity          =      0;
float        temperatureC      =      0;

void setup() {
  // initialize serial communication at 115200 bits per second:
    Serial.begin(115200);
    while(!Serial){;}
    in_string.reserve(BUFFER_SIZE);
    int j = 0;
    for(int i=22; i<30; i++) {
      relay_pins[j] = i;
      pinMode(i, OUTPUT);
      digitalWrite(i, HIGH);
      j++;
    }
    pinMode(30, OUTPUT);
    digitalWrite(30, LOW);
    for(int i=2; i<=13; i++) {
      pinMode(i, OUTPUT);
    }
//   pinMode(DAC0, OUTPUT);
//   pinMode(DAC1, OUTPUT);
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
      Serial.print("Set HIGH: ");
      Serial.println(numerical_val, DEC);
      digitalWrite(numerical_val, HIGH);
    }

    if (cmd == 'c'){ // Clear the digital pin output to HIGH.
      numerical_val = strtol( in_string.c_str(), &p_end, 10);
      Serial.print("Set LOW: ");
      Serial.println(numerical_val, DEC);
      digitalWrite(numerical_val, LOW);
    }
    if (cmd == 'd'){ //Write to analog pin.
      int pin = 2;
      int pwm_val = 0.0;
      if ( sscanf(in_string.c_str(), "+%d,%d\n", &pin, &pwm_val)) {
        Serial.print("Set PIN ");
        Serial.print(pin);
        Serial.print(" to: ");
        Serial.println(pwm_val, DEC);
        analogWrite(pin, pwm_val);
      }
    }

    // if (cmd == 'd'){ //Write to pin 2.
    //   numerical_val = strtol( in_string.c_str(), &p_end, 10);
    //   Serial.print("Set PIN 2 to: ");
    //   Serial.println(numerical_val, DEC);
    //   analogWrite(2, numerical_val);
    // }
    //
    // if (cmd == 'e'){ //Write to pin 3.
    //   numerical_val = strtol( in_string.c_str(), &p_end, 10);
    //   Serial.print("Set PIN 3 to: ");
    //   Serial.println(numerical_val, DEC);
    //   analogWrite(3, numerical_val);
    // }
    //
    // if (cmd == 'f'){ //Write to pin 4.
    //   numerical_val = strtol( in_string.c_str(), &p_end, 10);
    //   Serial.print("Set PIN 4 to: ");
    //   Serial.println(numerical_val, DEC);
    //   analogWrite(4, numerical_val);
    // }
    if (cmd == 'm') { //Set multiple states
      int states[8] = {};
      if ( sscanf(in_string.c_str(), "+[%d,%d,%d,%d,%d,%d,%d,%d]\n", &states[0], &states[1], &states[2], &states[3], &states[4], &states[5], &states[6], &states[7])) {
        Serial.print("Setting to:");
        for (int i=0; i<8; i++){
          Serial.print(states[i]);
          Serial.print(",");
          digitalWrite(relay_pins[i], states[i]);
        }
      Serial.println("");
      }
    }

    if (cmd == 'r'){ // Read analog inputs.
      for (int i=0; i<=15; i++) {
        Serial.print("A");
        Serial.print(i);
        Serial.print(": ");
//        analogRead(i);
        Serial.print(float(analogRead(i))/1024.0*5.0);
        Serial.println("V.");
      }
    }


    if (cmd == 'p'){ // Ping
      Serial.println("Arduino is active and listening.");
    }

    in_string = ""; // Clear the message buffer
    end_input = false; // Reset the flag
  }
  delay(100);        // delay in between reads for stability
}

void serial_event() {
  while (Serial.available()) {
    char in_char = (char)Serial.read();
    in_string += in_char; // Add the character to the string message.
    if (in_char == '\n') {
      end_input= true; // Flag saying that the message is ready.
    }
  }
}
