#pragma once
// Logic that does not touch hardware: each press of the button steps the brightness up one of 4 levels, then back to the dimmest.
inline int next_level(int level) { return (level + 1) % 4; }
inline int brightness(int level) { return 45 * (level + 1); }  // 45, 90, 135, 180 out of 255
