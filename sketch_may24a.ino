#include <EEPROM.h>
#include "config.h"

void printConfig() {
    Serial.print("NTC_interval: ");
    Serial.println(config.NTC_interval);
    Serial.print("TPSgazi_interval: ");
    Serial.println(config.TPSgazi_interval);
    Serial.print("Brake_interval: ");
    Serial.println(config.Brake_interval);
    Serial.print("Suspension_interval: ");
    Serial.println(config.Suspension_interval);

    Serial.print("TPS5_min: ");
    Serial.println(config.TPS5_min);
    Serial.print("TPS5_max: ");
    Serial.println(config.TPS5_max);

    Serial.print("TPS12_min: ");
    Serial.println(config.TPS12_min);
    Serial.print("TPS12_max: ");
    Serial.println(config.TPS12_max);

    Serial.print("BrakeTravel_min: ");
    Serial.println(config.BrakeTravel_min);
    Serial.print("BrakeTravel_max: ");
    Serial.println(config.BrakeTravel_max);

    Serial.print("STrFR_min: ");
    Serial.println(config.STrFR_min);
    Serial.print("STrFR_max: ");
    Serial.println(config.STrFR_max);
    Serial.print("STrFL_min: ");
    Serial.println(config.STrFL_min);
    Serial.print("STrFL_max: ");
    Serial.println(config.STrFL_max);

    Serial.print("STrFR_calibration_max: ");
    Serial.println(config.STrFR_calibration_max);
    Serial.print("STrFL_calibration_max: ");
    Serial.println(config.STrFL_calibration_max);

    
}

void setup() {
    Serial.begin(115200);
    while (!Serial) {
        ; // wait for serial port to connect. Needed for native USB port only
    }

    if (!loadConfig()) {
        loadDefaultConfig();
        writeConfig();
    }
    
    printConfig();
}

void loop() {
    if (Serial.available()) {
        String command = Serial.readStringUntil('\n');
        
        if (command == "READ_CONFIG") {
            if (loadConfig()) {
                Serial.write((uint8_t*)&config, sizeof(Config));
            } else {
                Serial.println("ERROR: Failed to load config");
            }
        } 
        else if (command == "WRITE_CONFIG") {
            Serial.println("READY");
            unsigned long startTime = millis();
            size_t bytesRead = 0;
            while (bytesRead < sizeof(Config)) {
                if (Serial.available()) {
                    ((char*)&config)[bytesRead] = Serial.read();
                    bytesRead++;
                    startTime = millis();  // Reset the timeout on each received byte
                } else if (millis() - startTime > 10000) { // 10-second timeout
                    Serial.print("TIMEOUT: Received ");
                    Serial.print(bytesRead);
                    Serial.print(" bytes out of ");
                    Serial.println(sizeof(Config));
                    return;
                }
            }
            
            if (bytesRead == sizeof(Config)) {
                writeConfig();
                Serial.println("OK");
                printConfig();  // Print the new configuration for verification
            } else {
                Serial.print("ERROR: Incomplete data. Received ");
                Serial.print(bytesRead);
                Serial.print(" bytes, expected ");
                Serial.println(sizeof(Config));
            }
        }
    }
}