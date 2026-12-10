// 引脚定义：逐条照 04-wiring/interface.json 的 pins 抄来，别处不许写死脚号。
#pragma once

#define PIN_LIGHT_ADC    3   // 光线模拟量 -> light_dfr0026.SIG（ADC1 通道 3）
#define PIN_OLED_CLK     4   // 屏幕 SPI 时钟 -> oled_13_sh1106.CLK
#define PIN_OLED_DIN     5   // 屏幕 SPI 数据 -> oled_13_sh1106.DIN
#define PIN_OLED_CS      0   // 屏幕片选 -> oled_13_sh1106.CS
#define PIN_OLED_DC      20  // 屏幕 数据/命令 -> oled_13_sh1106.DC
#define PIN_OLED_RST     21  // 屏幕复位 -> oled_13_sh1106.RST
#define PIN_I2C_SDA      6   // I2C 数据 -> stcc4_dfr.SDA
#define PIN_I2C_SCL      7   // I2C 时钟 -> stcc4_dfr.SCL
#define PIN_RING_DIN     1   // 灯圈数据 -> ws2812_ring12.DIN（串 330 欧）

// 总线和数量（interface.json buses）
#define I2C_BUS_NUM      0   // C3 只有一条 I2C
#define RING_LED_COUNT   12  // buses.ws2812.leds
// 板上自带彩灯在 GPIO10（unused_pins），上电默认不亮，自检程序不去动它。
