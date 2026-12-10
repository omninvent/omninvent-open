// Living Portrait - logic that does not touch hardware.
// Plain C++ only (no Arduino headers), so it can be tested on a computer.
#pragma once
#include <stdint.h>
#include <stddef.h>

namespace core {

// ---------- Light sensor (VEML7700) ----------
// Raw count to lux, for gain x1 and 100 ms integration time (0.0576 lux per count,
// VEML7700 datasheet / app note). Above about 1000 lux the chip reads a little low;
// that does not matter for "is the room dark".
float veml7700Lux(uint16_t raw);

// Config word we write: gain x1, 100 ms, no interrupt, power on.
const uint16_t VEML7700_CONFIG = 0x0000;

// ---------- Night dimming ----------
// Turns room light (lux) into screen brightness 0..100.
// 0 means backlight off. Two thresholds (hysteresis) stop it flickering at dusk.
struct DimmerConfig {
    float offBelowLux;   // go dark below this
    float onAboveLux;    // wake back up above this (must be > offBelowLux)
    float fullAtLux;     // 100% at or above this
    int   minPercent;    // dimmest picture while still on
};
DimmerConfig defaultDimmer();

class Dimmer {
public:
    explicit Dimmer(const DimmerConfig& c);
    int update(float lux);   // returns 0..100
    bool isOn() const { return on_; }
private:
    DimmerConfig c_;
    bool on_;
};

// ---------- Walk-up detection ----------
// VL53L0X range: readings of 8190/8191 or above 2000 mm mean "nothing seen".
bool distancePlausible(uint16_t mm);

enum PresenceState { IDLE = 0, WAKE = 1 };

struct PresenceConfig {
    uint16_t wakeWithinMm;    // someone closer than this counts
    int      samplesToWake;   // this many close readings in a row
    uint32_t holdMs;          // stay awake this long after the last close reading
};
PresenceConfig defaultPresence();

class Presence {
public:
    explicit Presence(const PresenceConfig& c);
    PresenceState update(uint16_t mm, uint32_t nowMs);
    PresenceState state() const { return s_; }
private:
    PresenceConfig c_;
    PresenceState s_;
    int closeRun_;
    uint32_t lastCloseMs_;
};

// ---------- Self-test bookkeeping ----------
// Counts repeated reads of one value (for example a chip ID).
// Passes only if at least one read was made and every read was right.
struct CommStats {
    uint32_t total;
    uint32_t ok;
    uint32_t wrongValue;
    uint32_t noReply;
};
void commReset(CommStats& s);
void commRecord(CommStats& s, bool replied, bool valueOk);
bool commPassed(const CommStats& s);

// How many of the expected addresses are missing from a bus scan.
int missingAddresses(const uint8_t* found, size_t nFound,
                     const uint8_t* expected, size_t nExpected);

} // namespace core
