#include <Adafruit_MAX31856.h>
#include <Wire.h>

String       in_string              =      "";
boolean      end_input              =   false;
int          BUFFER_SIZE            =     200;
int          relay_pins[8]          =      {};
float        humidity               =       0;
float        temperatureC           =       0;
int          bath_pin               =      30;
int          light_curtain_pin      =      31;
int          generator_error_pin    =      53;
int          tc0_pin                =      49;
Adafruit_MAX31856 maxthermo         =  Adafruit_MAX31856(tc0_pin);
//unsigned long WATCHDOG_TIMEOUT = 600000; // 10 minutes in milliseconds.
unsigned long WATCHDOG_TIMEOUT = 7200000; // 2 hours in milliseconds.
// unsigned long WATCHDOG_TIMEOUT = 5000; // 5 seconds in milliseconds.
unsigned long last_message_time = 0;
bool IS_TIMED_OUT = false;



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
    pinMode(bath_pin, OUTPUT);
    pinMode(light_curtain_pin, INPUT);
    digitalWrite(bath_pin, LOW);
    for(int i=2; i<=13; i++) {
      pinMode(i, OUTPUT);
    }
    pinMode(generator_error_pin, INPUT);

    // PWM pins D9 and D10 to frequency 30.64Hz
    TCCR2B = TCCR2B & B11111000 | B00000111;  // for PWM frequency of 30.64 Hz

    if (!maxthermo.begin()) {
      Serial.println("Could not initialize thermocouple.");
      while (1) delay(10);
    }
    maxthermo.setThermocoupleType(MAX31856_TCTYPE_J);

    last_message_time = millis(); // for timeout tracking.
    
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
      numerical_val = strtol( in_string.c_str(), &p_end, 10);
      int result = digitalRead(int(numerical_val));
      Serial.println(result);
    }

    if (cmd == 'p'){ // Ping
      Serial.println("Arduino is active and listening.");
    }

    if (cmd == 't'){ // Read temperature
       readThermocouple();
    }

    in_string = ""; // Clear the message buffer
    end_input = false; // Reset the flag
  }
  delay(100);        // delay in between reads for stability
  checkTimeout();
}
//
//void readGenerator() {
//  int val = digitalRead(generator_error_pin);   // read the input pin
//  Serial.print("Generator error: ");
//  Serial.println(val);
//}

void readThermocouple(){
  Serial.println(maxthermo.readThermocoupleTemperature());
}

void serial_event() {
  while (Serial.available()) {
    char in_char = (char)Serial.read();
    in_string += in_char; // Add the character to the string message.
    if (in_char == '\n') {
      end_input= true; // Flag saying that the message is ready.
    }
    IS_TIMED_OUT = false;
    last_message_time = millis();
  }
}

void checkTimeout() {
  if (!IS_TIMED_OUT) {
    if( millis() - last_message_time > WATCHDOG_TIMEOUT ) {
    // If time between now and last message exceeds timeout, set PWM to 0.
      // Don't need to constantly set to low once watchdog times out, just do it once.
//      setPWM(0);
//      digitalWrite(LED_BUILTIN, LOW);
      IS_TIMED_OUT = true;
    }
  } else {
//    Serial.println("TIMED OUT.");
  }
}
