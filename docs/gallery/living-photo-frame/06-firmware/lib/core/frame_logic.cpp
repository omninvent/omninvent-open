#include "frame_logic.h"
#include <string.h>
#include <ctype.h>

namespace core {

Inputs decodeExpander(uint8_t port, uint8_t motionBit, uint8_t buttonBit) {
    Inputs in;
    in.motion = (port >> motionBit) & 1u;
    in.buttonPressed = !((port >> buttonBit) & 1u);
    return in;
}

ScreenTimer::ScreenTimer(uint32_t idleMs) : idleMs_(idleMs), lastMotionMs_(0), on_(true) {}

bool ScreenTimer::update(uint32_t nowMs, bool motion) {
    if (motion) {
        lastMotionMs_ = nowMs;
        on_ = true;
    } else if (on_ && (uint32_t)(nowMs - lastMotionMs_) >= idleMs_) {
        on_ = false;
    }
    return on_;
}

Button::Button(uint32_t debounceMs, uint32_t longMs)
    : debounceMs_(debounceMs), longMs_(longMs), raw_(false), stable_(false),
      longFired_(false), rawChangeMs_(0), pressStartMs_(0) {}

ButtonEvent Button::update(uint32_t nowMs, bool rawPressed) {
    if (rawPressed != raw_) {
        raw_ = rawPressed;
        rawChangeMs_ = nowMs;
    }
    ButtonEvent ev = ButtonEvent::None;
    if (raw_ != stable_ && (uint32_t)(nowMs - rawChangeMs_) >= debounceMs_) {
        stable_ = raw_;
        if (stable_) {
            pressStartMs_ = nowMs;
            longFired_ = false;
        } else if (!longFired_) {
            ev = ButtonEvent::ShortPress;
        }
    }
    if (stable_ && !longFired_ && (uint32_t)(nowMs - pressStartMs_) >= longMs_) {
        longFired_ = true;
        ev = ButtonEvent::LongPress;
    }
    return ev;
}

int nextClip(int current, int count) {
    if (count <= 0) return -1;
    if (current < 0 || current >= count - 1) return 0;
    return current + 1;
}

static bool endsWithNoCase(const char* s, const char* suffix) {
    size_t n = strlen(s), m = strlen(suffix);
    if (m > n) return false;
    for (size_t i = 0; i < m; ++i) {
        if (tolower((unsigned char)s[n - m + i]) != tolower((unsigned char)suffix[i])) return false;
    }
    return true;
}

bool isClipFile(const char* name) {
    if (!name || name[0] == '.' ) return false;  // skip hidden files like ._clip.mjpeg
    return endsWithNoCase(name, ".mjpeg") || endsWithNoCase(name, ".mjpg");
}

}  // namespace core
