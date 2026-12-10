#include "pincheck.h"

namespace core {

static bool is_flash_pin(int g) { return g >= 6 && g <= 11; }
static bool is_strap_pin(int g) { return g == 0 || g == 2 || g == 5 || g == 12 || g == 15; }
static bool is_uart0(int g) { return g == 1 || g == 3; }
static bool is_input_only(int g) { return g >= 34 && g <= 39; }
static bool exists(int g) { return (g >= 0 && g <= 39) && g != 20 && g != 24 && !(g >= 28 && g <= 31); }

PinReport check_pins(const PinEntry* pins, size_t n) {
  PinReport r;
  auto bad = [&](const std::string& s) {
    if (r.problems == 0) r.detail = s;
    r.problems++;
  };
  for (size_t i = 0; i < n; ++i) {
    r.checked++;
    int g = pins[i].gpio;
    std::string nm = pins[i].name;
    if (!exists(g)) { bad(nm + " 用了不存在的 GPIO" + std::to_string(g)); continue; }
    if (is_flash_pin(g)) bad(nm + " 用了内部存储的脚");
    if (is_strap_pin(g)) bad(nm + " 用了启动时要看电平的脚");
    if (is_uart0(g)) bad(nm + " 占了下载串口");
    if (pins[i].output && is_input_only(g)) bad(nm + " 只能输入却当输出");
    for (size_t j = 0; j < i; ++j)
      if (pins[j].gpio == g) bad(nm + " 和 " + pins[j].name + " 重复");
  }
  return r;
}

}  // namespace core
