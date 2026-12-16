#pragma once
// Logic that does not touch hardware: each press of the button steps the brightness up one of 4 levels, then back to the dimmest.
inline int next_level(int level) { return (level + 1) % 4; }
inline int brightness(int level) { return 15 * (level + 1); }  // 15, 30, 45, 60 out of 255: 12 LEDs stay under the ring's 200 mA
