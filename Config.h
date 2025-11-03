#ifndef CONFIG_H
#define CONFIG_H
#include <stdint.h>

struct Config {
    uint32_t NTC_interval;
    uint32_t TPSgazi_interval;
    uint32_t Brake_interval;
    uint32_t Suspension_interval;

    int32_t TPS5_min;
    int32_t TPS5_max;

    int32_t TPS12_min;
    int32_t TPS12_max;

    int32_t BrakeTravel_min;
    int32_t BrakeTravel_max;

    int32_t STrFR_min;
    int32_t STrFR_max;
    int32_t STrFL_min;
    int32_t STrFL_max;

    int32_t STrFR_calibration_max; // maximums on air
    int32_t STrFL_calibration_max;

    
};

extern Config config;

void loadDefaultConfig();
void writeConfig();
bool loadConfig();
uint16_t calculateChecksum(const Config &config);

#endif /* CONFIG_H */
