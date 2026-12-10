// 引脚定义：每一行对应 04-wiring/interface.json 里 pins 的一条。
// 只在这里写 GPIO 号，别的文件一律用这些名字。
#pragma once

#define PIN_PAN_PWM    16  // 转头舵机控制  servo_pan  -> base_board J1
#define PIN_TILT_PWM   17  // 点头舵机控制  servo_tilt -> base_board J2
#define PIN_FIN_L_PWM  32  // 左鳍舵机控制  servo_fin_L -> base_board J3
#define PIN_FIN_R_PWM  33  // 右鳍舵机控制  servo_fin_R -> base_board J4
#define PIN_LCD_MOSI   23  // 屏幕数据 DIN（VSPI）
#define PIN_LCD_SCLK   18  // 屏幕时钟 CLK（VSPI）
#define PIN_LCD_CS     21  // 屏幕片选 CS
#define PIN_LCD_DC     19  // 命令/数据切换 DC
#define PIN_LCD_RST    22  // 屏幕复位 RST
#define PIN_LCD_BL      4  // 背光 BL（PWM 调亮度）
#define PIN_I2S_BCLK   26  // 麦克风位时钟 SCK（两个麦共用）
#define PIN_I2S_WS     25  // 左右声道时钟 WS（两个麦共用）
#define PIN_I2S_DATA   35  // 麦克风数据 SD（只能输入）
