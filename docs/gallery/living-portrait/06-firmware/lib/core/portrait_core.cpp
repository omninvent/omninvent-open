#include "portrait_core.h"
#include <math.h>

namespace core {

float veml7700Lux(uint16_t raw) {
    return raw * 0.0576f;
}

DimmerConfig defaultDimmer() {
    DimmerConfig c;
    c.offBelowLux = 1.0f;   // a fully dark room
    c.onAboveLux  = 3.0f;   // a lamp turned on
    c.fullAtLux   = 200.0f; // a normally lit living room
    c.minPercent  = 25;
    return c;
}

Dimmer::Dimmer(const DimmerConfig& c) : c_(c), on_(true) {}

int Dimmer::update(float lux) {
    if (lux < 0) lux = 0;
    if (on_ && lux < c_.offBelowLux) on_ = false;
    else if (!on_ && lux > c_.onAboveLux) on_ = true;
    if (!on_) return 0;
    if (lux >= c_.fullAtLux) return 100;
    // Eyes see light on a log scale, so ramp on log(lux).
    float lo = log10f(c_.offBelowLux);
    float hi = log10f(c_.fullAtLux);
    float x = (log10f(lux < c_.offBelowLux ? c_.offBelowLux : lux) - lo) / (hi - lo);
    int pct = c_.minPercent + (int)(x * (100 - c_.minPercent) + 0.5f);
    if (pct < c_.minPercent) pct = c_.minPercent;
    if (pct > 100) pct = 100;
    return pct;
}

bool distancePlausible(uint16_t mm) {
    return mm >= 20 && mm <= 2000;
}

PresenceConfig defaultPresence() {
    PresenceConfig c;
    c.wakeWithinMm = 1500;
    c.samplesToWake = 3;
    c.holdMs = 10000;
    return c;
}

Presence::Presence(const PresenceConfig& c)
    : c_(c), s_(IDLE), closeRun_(0), lastCloseMs_(0) {}

PresenceState Presence::update(uint16_t mm, uint32_t nowMs) {
    bool close = distancePlausible(mm) && mm <= c_.wakeWithinMm;
    if (close) {
        closeRun_++;
        lastCloseMs_ = nowMs;
        if (closeRun_ >= c_.samplesToWake) s_ = WAKE;
    } else {
        closeRun_ = 0;
        if (s_ == WAKE && (uint32_t)(nowMs - lastCloseMs_) >= c_.holdMs) s_ = IDLE;
    }
    return s_;
}

void commReset(CommStats& s) { s.total = s.ok = s.wrongValue = s.noReply = 0; }

void commRecord(CommStats& s, bool replied, bool valueOk) {
    s.total++;
    if (!replied) s.noReply++;
    else if (!valueOk) s.wrongValue++;
    else s.ok++;
}

bool commPassed(const CommStats& s) {
    return s.total > 0 && s.ok == s.total;
}

int missingAddresses(const uint8_t* found, size_t nFound,
                     const uint8_t* expected, size_t nExpected) {
    int missing = 0;
    for (size_t i = 0; i < nExpected; i++) {
        bool hit = false;
        for (size_t j = 0; j < nFound; j++) if (found[j] == expected[i]) { hit = true; break; }
        if (!hit) missing++;
    }
    return missing;
}

} // namespace core
