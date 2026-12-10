// Frame logic that does not touch hardware. Standard C++ only.
#pragma once
#include <stdint.h>
#include <stddef.h>

namespace core {

// What the add-on input board reports in one read.
struct Inputs {
    bool motion;          // someone in front of the frame
    bool buttonPressed;   // setup button held down
};

// Turn the add-on board's 8-bit port value into inputs.
// motionBit is active high, buttonBit is active low (pull-up, button to ground).
Inputs decodeExpander(uint8_t port, uint8_t motionBit, uint8_t buttonBit);

// Screen on/off by motion. Turns on at once when motion is seen,
// turns off after idleMs with no motion.
class ScreenTimer {
public:
    explicit ScreenTimer(uint32_t idleMs);
    // Feed one reading. Returns true if the screen should be on.
    bool update(uint32_t nowMs, bool motion);
    bool isOn() const { return on_; }
private:
    uint32_t idleMs_;
    uint32_t lastMotionMs_;
    bool on_;
};

// Setup button: debounce plus short/long press.
enum class ButtonEvent { None, ShortPress, LongPress };

class Button {
public:
    Button(uint32_t debounceMs, uint32_t longMs);
    ButtonEvent update(uint32_t nowMs, bool rawPressed);
private:
    uint32_t debounceMs_, longMs_;
    bool raw_, stable_, longFired_;
    uint32_t rawChangeMs_, pressStartMs_;
};

// Pick the next clip in a loop. Returns -1 if there are no clips.
int nextClip(int current, int count);

// Is this a clip file the frame plays? (".mjpeg" or ".mjpg", any case)
bool isClipFile(const char* name);

}  // namespace core
