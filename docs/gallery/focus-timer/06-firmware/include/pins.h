// 引脚定义：每一行对应 04-wiring/interface.json 里 "pins" 的一条，值是 GPIO 号。
// 程序其他地方不许直接写脚号，只用这里的名字。
#pragma once

#define PIN_ENC_A     0   // 旋钮 A 相（内部上拉）
#define PIN_ENC_B     1   // 旋钮 B 相（内部上拉）
#define PIN_ENC_SW    3   // 旋钮按下（内部上拉，按下读到 0）
#define PIN_OLED_CLK  4   // 屏时钟（SPI）
#define PIN_OLED_DC   5   // 屏 命令/数据 选择
#define PIN_OLED_DIN  6   // 屏数据（SPI）
#define PIN_RING_DIN  7   // 灯环数据（经 330Ω）
#define PIN_SPK_PWM   20  // 喇叭驱动（经 1kΩ 到三极管，10kΩ 下拉）
#define PIN_OLED_RST  21  // 屏复位
