/**************************************************************************
    This is a test for the CFF_ChipCap2 Library
    
    This test will put the ChipCap2 Sensor into Command Mode,
    Set a High and Low Alarm Value,
    Then go back into Normal Mode and then print Temperature and Humidity
    every 5 seconds.
***************************************************************************/

#include <Wire.h>
#include "CFF_ChipCap2.h"
#define NUM_CHIPCAP 2

int x[3] = {1, 2, 3};
CFF_ChipCap2 cc2s[NUM_CHIPCAP] = {CFF_ChipCap2(0x29), CFF_ChipCap2(0x2A)};
CFF_ChipCap2 cc2 = CFF_ChipCap2(0x28);
  
void setup()
{
  
  Serial.begin(9600);
  for (int i=0;i<NUM_CHIPCAP;i++) {
    cc2s[i].begin();
  }
  
  cc2.begin();
  
//  cc2.configPowerPin(5);
//  Serial.print("Start command mode");
//  cc2.startCommandMode();
//  delay(100);
//  if (cc2.status == CCF_CHIPCAP2_STATUS_COMMANDMODE)
//  {
//    Serial.print("ChipCap2 is now in command mode!\n"); 
//    Serial.print("Setting New Alarm Values\n"); 
//    // Set Alarm Registers
//    cc2.setAlarmHighVal(29);
//    delay(100);
//    cc2.setAlarmLowVal(18);
//    delay(100);
//
//    Serial.print("Address: ");
//    Serial.println(cc2.addr());
//
/////    cc2.changeAddress(0x29);
//    
//    Serial.print("Address: ");
//    Serial.println(cc2.addr());
//    
//    delay(100);
//
//    
//    
//    Serial.print("Going back into Normal mode\n"); 
//    // Go back to normal mode
//    cc2.startNormalMode();
//    delay(100);
//  }
//  else
//  {
//     Serial.print("ChipCap2 is in normal mode.\n"); 
//  }
  delay(2);
  Serial.println("ChipCap2's are in Normal mode.");
  cc2.configReadyPin(2);
  cc2.configAlarmLowPin(3);
  cc2.configAlarmHighPin(4);
}

void loop()
{
  
  while (1)
  {
    if (cc2.dataReady() == true)
    {
      Serial.println("Read sensors...");
      cc2.readSensor();
      Serial.print("Address: ");    
      Serial.print(cc2.addr());
      
      Serial.print(" Humidity: ");
      Serial.print(cc2.humidity);
  
      Serial.print(" Temperature C: ");
      Serial.println(cc2.temperatureC);

      for (int i=0;i<NUM_CHIPCAP;i++) {
        cc2s[i].readSensor();
        Serial.print("Address: ");    
        Serial.print(cc2s[i].addr());
        
        Serial.print(" Humidity: ");
        Serial.print(cc2s[i].humidity);
    
        Serial.print(" Temperature C: ");
        Serial.println(cc2s[i].temperatureC);
      }
//      Serial.print("Temperature F: ");
//      Serial.print(cc2.temperatureF);
//      Serial.print("\n");
    }
    delay(2000);
  }
}
