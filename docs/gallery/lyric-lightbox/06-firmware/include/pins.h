// 引脚表：每一行对应 04-wiring/interface.json 里的一条。别处不许写死引脚号。
#pragma once

#define PIN_I2S_BCLK   26  // I2S 位时钟 -> 功放 BCLK
#define PIN_I2S_LRC    25  // I2S 左右声道时钟 -> 功放 LRC
#define PIN_I2S_DIN    22  // I2S 声音数据 -> 功放 DIN
#define PIN_UART2_TX   17  // 串口发（歌名、进度）-> 屏幕板 P2.GPIO6
#define PIN_UART2_RX   16  // 串口收（开灯/关灯）<- 屏幕板 P2.GPIO5
#define PIN_LED_DATA   18  // 彩灯数据 -> 330Ω -> 灯环 DIN
