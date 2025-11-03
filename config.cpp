#include "config.h"
#include <EEPROM.h>
#include <cstring>  // for memcpy

Config config;

void loadDefaultConfig() {
    config.NTC_interval = 1000;
    config.TPSgazi_interval = 2000;
    config.Brake_interval = 3000;
    config.Suspension_interval = 4000;

    config.TPS5_min = 0;
    config.TPS5_max = 1023;

    config.TPS12_min = 0;
    config.TPS12_max = 4095;

    config.BrakeTravel_min = 0;
    config.BrakeTravel_max = 100;

    config.STrFR_min = 0;
    config.STrFR_max = 100;
    config.STrFL_min = 0;
    config.STrFL_max = 100;

    config.STrFR_calibration_max = 500;
    config.STrFL_calibration_max = 500;

}

void writeConfig() {
    uint8_t buffer[sizeof(Config) + sizeof(uint16_t)];
    memcpy(buffer, &config, sizeof(Config));
    uint16_t checksum = calculateChecksum(config);
    memcpy(buffer + sizeof(Config), &checksum, sizeof(uint16_t));
    for (size_t i = 0; i < sizeof(buffer); ++i) {
        EEPROM.write(i, buffer[i]);
    }
}

bool loadConfig() {
    uint8_t buffer[sizeof(Config) + sizeof(uint16_t)];
    for (size_t i = 0; i < sizeof(buffer); ++i) {
        buffer[i] = EEPROM.read(i);
    }
    uint16_t storedChecksum;
    memcpy(&config, buffer, sizeof(Config));
    memcpy(&storedChecksum, buffer + sizeof(Config), sizeof(uint16_t));
    uint16_t calculatedChecksum = calculateChecksum(config);
    return storedChecksum == calculatedChecksum;
}

uint16_t calculateChecksum(const Config &config) {
    const uint8_t *data = reinterpret_cast<const uint8_t *>(&config);
    uint16_t checksum = 0;
    for (size_t i = 0; i < sizeof(Config); ++i) {
        checksum += data[i];
    }
    return checksum;
}
