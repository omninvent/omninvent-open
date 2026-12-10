// Hardware-free logic for the Pebble Weather Clock. Standard C++ only, no Arduino headers.
#pragma once
#include <cstddef>
#include <cstdint>

namespace core {

// ---- Rain glow decision -------------------------------------------------
// Turns on when the rain chance in the next hour reaches ON_PCT,
// turns off only when it drops below OFF_PCT. The gap stops the light
// from flickering on and off when the chance hovers around one number.
constexpr int RAIN_ON_PCT = 50;
constexpr int RAIN_OFF_PCT = 30;

// Highest rain chance (0-100) among the forecast slots that fall in the next hour.
// Bad values (<0 or >100) are ignored. Returns -1 if there is no usable value.
int maxRainChance(const int* pct, size_t n);

class RainGlow {
 public:
  // Feed the newest next-hour rain chance. Returns whether the glow should be on.
  // A value of -1 (no data, e.g. Wi-Fi down) keeps the current state.
  bool update(int nextHourPct);
  bool on() const { return on_; }

 private:
  bool on_ = false;
};

// ---- LED ring brightness ------------------------------------------------
// Ring brightness is capped so the whole clock stays under the 2.5 W limit
// (step 4 budget: blue only, about 25% of full = 63 of 255, 72 mA).
constexpr uint8_t RING_CAP = 63;
constexpr int RING_LEDS = 12;

struct Rgb { uint8_t r, g, b; };

// Glow color for a given rain chance: soft blue, brighter as the chance rises,
// never above RING_CAP. Below RAIN_OFF_PCT the floor is a dim 1/4 of the cap.
Rgb rainColor(int pct);

// Slow "breathing" pulse for the rain glow (user request, 2026-12-03):
// one full breath (dim -> bright -> dim) every RAIN_PULSE_MS.
// The ring never goes fully dark; the dimmest point is PULSE_MIN_PCT of the glow.
constexpr uint32_t RAIN_PULSE_MS = 4000;
constexpr int PULSE_MIN_PCT = 15;

// Breath level 0-255 at time ms (any running millisecond counter).
// Smooth curve: dimmest at the start of each breath, brightest halfway through.
uint8_t pulseLevel(uint32_t ms);

// Rain glow color at time ms: rainColor(pct) scaled by the breath level.
// Never brighter than rainColor(pct), so it stays inside the power cap.
Rgb rainPulse(int pct, uint32_t ms);

// Clamp any color so no channel exceeds RING_CAP.
Rgb capColor(Rgb c);

// Rough ring current in mA at this color on all LEDs:
// about 1 mA idle per LED plus up to 20 mA per color channel at full.
// Typical WS2812 figures, not measured on this ring.
int ringCurrentMa(Rgb c, int leds = RING_LEDS);

// ---- Clock face ---------------------------------------------------------
// 24 h time -> US style "7:05 PM". out needs at least 9 bytes.
// Returns false (and writes "--:--") on bad input.
bool formatTime12(int hour, int minute, char* out, size_t outLen);

// Weather icon for a WMO weather code (the code system Open-Meteo uses).
enum class Icon { Clear, PartlyCloudy, Cloudy, Fog, Drizzle, Rain, Snow, Storm, Unknown };
Icon iconForWmo(int code);

}  // namespace core
