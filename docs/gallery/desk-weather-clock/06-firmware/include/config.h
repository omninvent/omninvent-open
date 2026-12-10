// 不是引脚的常量。引脚只在 pins.h 里（工作台照接线表生成）。
#pragma once

// 屏：2.0 寸 IPS，ST7789 驱动，240 x 320
#define LCD_WIDTH        240
#define LCD_HEIGHT       320
#define LCD_SPI_HZ       40000000UL

// 背光 PWM
#define BL_PWM_FREQ_HZ   5000
#define BL_PWM_BITS      8

// 温湿度传感器 DFRobot AHT20，I2C 地址出自 04-wiring/interface.json
#define TH_I2C_ADDR      0x38
#define I2C_FREQ_HZ      100000
#define I2C_TIMEOUT_MS   50

// 自检参数
#define I2C_SCAN_TRIES       10     // 刚上电的传感器头几秒可能不应答：扫 10 轮
#define I2C_SCAN_GAP_MS      300    // 每轮间隔，合计约 3 秒
#define TH_SAMPLES           300    // 连读 300 次，每次约 80 毫秒，共约 25 秒
#define TH_MEASURE_WAIT_MS   80     // AHT20 规格：发测量命令后等 80 毫秒
#define TH_BUSY_TIMEOUT_MS   200    // 等测量完成的上限
#define SERIAL_WAIT_MS       3000   // 等电脑串口连上的上限，没连也往下走
#define BREATH_RISE_RH       5.0f   // 哈气测试：湿度上升 5 个百分点算通过

// 时区：北京时间，UTC+8
#define TZ_OFFSET_MIN    480
