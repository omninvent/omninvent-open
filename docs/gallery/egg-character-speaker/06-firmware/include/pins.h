// 引脚定义：全部来自 04-wiring/interface.json 的 pins[]，一行对应一条，别处不许写死脚号。
// 主控：微雪 ESP32-S3-Touch-LCD-1.46（ESP32-S3R8）
#pragma once

// pins[0]: gpio 44, out, led_ring.DIN, 灯环数据（单线彩灯协议）
#define PIN_LED_RING_DATA 44
// pins[1]: gpio 43, in, misc.顶部按键.脚1, 顶部按键（静音/唤醒），按下=低电平
#define PIN_TOP_BUTTON 43

// 灯环颗数来自第 2 步零件清单：DFRobot WS2812-16
#define LED_RING_COUNT 16
