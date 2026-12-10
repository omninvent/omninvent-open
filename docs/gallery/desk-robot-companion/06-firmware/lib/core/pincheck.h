// 检查引脚表本身有没有问题（重复、用了不能用的脚、只能输入的脚被当输出）。
// 针对 ESP32-WROOM-32E（不带外扩内存）。纯计算。
#pragma once
#include <cstddef>
#include <string>

namespace core {

struct PinEntry {
  const char* name;
  int gpio;
  bool output;
};

struct PinReport {
  size_t checked = 0;
  size_t problems = 0;
  std::string detail;  // 第一条问题的说明
};

PinReport check_pins(const PinEntry* pins, size_t n);

}  // namespace core
