#include <Adafruit_MAX31856.h>
#include <Wire.h>

String              in_string              =                          "";
boolean             end_input              =                       false;
int                 BUFFER_SIZE            =                         200;
int                 relay_pins[8]          =                          {};
float               humidity               =                           0;
float               temperatureC           =                           0;
int                 bath_pin               =                          30;
int                 light_curtain_pin      =                          31;
int                 vts_switch_pin      =                             32;
int                 generator_error_pin    =                          53;
int                 tc0_pin                =                          49;
Adafruit_MAX31856   maxthermo              =  Adafruit_MAX31856(tc0_pin);
unsigned long       WATCHDOG_TIMEOUT       =                     7200000; // 2 hours in milliseconds.
unsigned long       last_message_time      =                           0;
bool                IS_TIMED_OUT           =                       false;
int                 colour[4]              =                   {0,0,0,0};
int                 red_led                =                          13;
int                 green_led              =                          12;
int                 blue_led               =                          11;
int                 white_led              =                           8;

String              COMMAND_PWM            =                       "PWM";
String              COMMAND_SET            =                       "SET";
String              COMMAND_CLEAR          =                     "CLEAR";
String              COMMAND_MULTISET       =                  "MULTISET";
String              COMMAND_READ           =                      "READ";
String              COMMAND_PING           =                      "PING";
String              COMMAND_THERMOCOUPLE   =              "THERMOCOUPLE";
String              COMMAND_LED            =                       "LED";
String              COMMAND_VTS_SWITCH   =                  "VTS_SWITCH";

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

    // may need to be pulled up or down
    pinMode(vts_switch_pin, INPUT);

    last_message_time = millis(); // for timeout tracking.

}
void loop() {
  readSerial();
  checkTimeout();
  delay(100);
}

void setLEDColour(String in_string){
        if ( sscanf(in_string.c_str(), "[%d,%d,%d,%d]\n", &colour[0], &colour[1], &colour[2], &colour[3])) {
          Serial.print("Setting LED RGBW:");
          Serial.print(colour[0]);
          Serial.print(" ");
          Serial.print(colour[1]);
          Serial.print(" ");
          Serial.print(colour[2]);
          Serial.print(" ");
          Serial.print(colour[3]);
          Serial.println("");
//          set_solid_LED_colour(colour);
          analogWrite(red_led, colour[0]);
          analogWrite(green_led, colour[1]);
          analogWrite(blue_led, colour[2]);
          analogWrite(white_led, colour[3]);

        }
}



void readThermocouple(int channel){
  Serial.print("Thermocouple ");
  Serial.print(channel);
  Serial.print(": ");
  Serial.println(maxthermo.readThermocoupleTemperature());
}

void readThermocouple(int channel){
  Serial.print("Thermocouple ");
  Serial.print(channel);
  Serial.print(": ");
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

void readSerial() {
  if (Serial.available() > 0) {
    // read string until newline
    String input = Serial.readStringUntil('\n');
    if (input.substring(0, COMMAND_SET.length()) == COMMAND_SET) {
      setPin(input.substring(COMMAND_SET.length()).toFloat());
    } else if (input.substring(0, COMMAND_CLEAR.length()) == COMMAND_CLEAR) {
      clearPin(input.substring(COMMAND_CLEAR.length()).toFloat());
    } else if (input.substring(0, COMMAND_PWM.length()) == COMMAND_PWM) {
      setPWM(input.substring(COMMAND_PWM.length()));
    } else if (input.substring(0, COMMAND_MULTISET.length()) == COMMAND_MULTISET) {
      setMultiplePins(input.substring(COMMAND_MULTISET.length()));
    } else if (input.substring(0, COMMAND_READ.length()) == COMMAND_READ) {
      readPin(input.substring(COMMAND_READ.length()).toFloat());
    } else if (input.substring(0, COMMAND_PING.length()) == COMMAND_PING) {
      ping();
    } else if (input.substring(0, COMMAND_THERMOCOUPLE.length()) == COMMAND_THERMOCOUPLE) {
      readThermocouple(input.substring(COMMAND_THERMOCOUPLE.length()).toFloat());
    } else if (input.substring(0, COMMAND_LED.length()) == COMMAND_LED) {
      setLEDColour(input.substring(COMMAND_LED.length()));
    } else if (input.substring(0, COMMAND_VTS_SWITCH.length()) == COMMAND_VTS_SWITCH) {
      int status = digitalRead(vts_switch_pin);
      serial.println(status);
    } else {
       Serial.print("INVALID INPUT: ");
       Serial.println(input);
    }
    // Also update current time since last message.
    last_message_time = millis();
    IS_TIMED_OUT = false;
  }
}

void ping(){
  Serial.println("Arduino is active and listening.");
}

void setMultiplePins(String in_string){
  int states[8] = {};
  if ( sscanf(in_string.c_str(), " [%d,%d,%d,%d,%d,%d,%d,%d]\n", &states[0], &states[1], &states[2], &states[3], &states[4], &states[5], &states[6], &states[7])) {
   Serial.print("Setting to:");
   for (int i=0; i<8; i++){
     Serial.print(states[i]);
     Serial.print(",");
     digitalWrite(relay_pins[i], states[i]);
   }
  Serial.println("");
  }
}

void setPin(int pin) {
  Serial.print("Set HIGH: ");
  Serial.println(pin, DEC);
  digitalWrite(pin, HIGH);
}

void readPin(int pin) {
  int result = digitalRead(int(pin));
  Serial.println(result);
}

void clearPin(int pin) {
  Serial.print("Set LOW: ");
  Serial.println(pin, DEC);
  digitalWrite(pin, LOW);
}

void setPWM(String in_string) {
  int pin = 2;
  int pwm_val = 0.0;
  if ( sscanf(in_string.c_str(), " %d,%d\n", &pin, &pwm_val)) {
    Serial.print("Set PIN ");
    Serial.print(pin);
    Serial.print(" to: ");
    Serial.println(pwm_val, DEC);
    analogWrite(pin, pwm_val);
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
