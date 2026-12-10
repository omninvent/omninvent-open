import json, pathlib

M = "esp32_c3_zero"
OLED = "oled_13_sh1106"
CO2 = "stcc4_dfr"
RING = "ws2812_ring12"
LIGHT = "light_dfr0026"
SPLIT = "pwr_split"   # 自制电源分线小板（洞洞板），见 extras

pins = [
    {"gpio": 3, "dir": "in", "to_part": LIGHT, "to_pin": "SIG", "signal": "光线模拟量",
     "note": "ADC1 通道 3。不联网，不过也避开了 ADC2（GPIO5）。模块接 3.3V，输出不会超过 3.3V。"},
    {"gpio": 4, "dir": "out", "to_part": OLED, "to_pin": "CLK", "signal": "屏幕 SPI 时钟", "note": "屏幕用出厂默认的 4 线 SPI，不用改板上小电阻。"},
    {"gpio": 5, "dir": "out", "to_part": OLED, "to_pin": "DIN", "signal": "屏幕 SPI 数据", "note": "GPIO5 是 ADC2 脚，这里只当数字口用，没关系。"},
    {"gpio": 0, "dir": "out", "to_part": OLED, "to_pin": "CS", "signal": "屏幕片选", "note": "C3 的 GPIO0 不是启动脚，可以放心用。"},
    {"gpio": 20, "dir": "out", "to_part": OLED, "to_pin": "DC", "signal": "屏幕 数据/命令 选择",
     "note": "GPIO20 原本是串口收脚；这块板子的日志走 USB 口，不占它。"},
    {"gpio": 21, "dir": "out", "to_part": OLED, "to_pin": "RST", "signal": "屏幕复位",
     "note": "GPIO21 是串口发脚，开机时会抖几下，只会让屏幕多复位几次，程序启动后会重新复位屏幕，无害。灯圈数据线故意不放这里，免得开机乱闪。"},
    {"gpio": 6, "dir": "io", "to_part": CO2, "to_pin": "SDA", "signal": "I2C 数据", "note": "总线上只有二氧化碳模块一个器件。"},
    {"gpio": 7, "dir": "io", "to_part": CO2, "to_pin": "SCL", "signal": "I2C 时钟", "note": "同上。"},
    {"gpio": 1, "dir": "out", "to_part": RING, "to_pin": "DIN", "signal": "灯圈数据",
     "note": "串 330 欧电阻。灯圈电源经二极管降到约 4.2V，3.3V 信号才认得准，见 extras。"},
]

unused = [
    {"gpio": 2, "why": "启动时要看电平的脚，空着"},
    {"gpio": 8, "why": "启动时要看电平的脚，空着"},
    {"gpio": 9, "why": "板上 BOOT 键占用，也是启动脚，空着"},
    {"gpio": 10, "why": "板上自带一颗彩灯占用，程序里把它关掉"},
    {"gpio": 18, "why": "USB 数据线 D-，不能用"},
    {"gpio": 19, "why": "USB 数据线 D+，不能用"},
    {"gpio": "11-17", "why": "接芯片内部存储，不能用（也没引出来）"},
]

def w(i, frm, to, color, length, volt, gauge, purpose):
    return {"id": f"W{i:02d}", "from": frm, "to": to, "color": color, "length_mm": length,
            "voltage": volt, "gauge": gauge, "purpose": purpose}

g = "26AWG 硅胶线"
wires = [
    # 电源主干：主板 -> 分线小板
    w(1, f"{M}.5V", f"{SPLIT}.5V_IN", "红", 50, "5V", g, "USB 来的 5V 送到分线板，只给灯圈用"),
    w(2, f"{M}.3V3", f"{SPLIT}.3V3_IN", "橙", 50, "3.3V", g, "主板 3.3V 送到分线板，给屏幕、二氧化碳模块、光线模块"),
    w(3, f"{M}.GND", f"{SPLIT}.GND_IN", "黑", 50, "0V", g, "主板唯一的地线脚，到分线板再分给 4 个器件"),
    # 分线板 -> 各器件电源
    w(4, f"{SPLIT}.LED_5V", f"{RING}.VCC", "红", 60, "约 4.2V（5V 过二极管）", g, "灯圈供电"),
    w(5, f"{SPLIT}.GND_1", f"{RING}.GND", "黑", 60, "0V", g, "灯圈地线"),
    w(6, f"{SPLIT}.3V3_1", f"{OLED}.VCC", "橙", 90, "3.3V", g, "屏幕供电"),
    w(7, f"{SPLIT}.GND_2", f"{OLED}.GND", "黑", 90, "0V", g, "屏幕地线"),
    w(8, f"{SPLIT}.3V3_2", f"{CO2}.VCC", "橙", 110, "3.3V", g, "二氧化碳模块供电（接 3.3V，I2C 电平跟主控一致）"),
    w(9, f"{SPLIT}.GND_3", f"{CO2}.GND", "黑", 110, "0V", g, "二氧化碳模块地线"),
    w(10, f"{SPLIT}.3V3_3", f"{LIGHT}.VCC", "橙", 110, "3.3V", g, "光线模块供电"),
    w(11, f"{SPLIT}.GND_4", f"{LIGHT}.GND", "黑", 110, "0V", g, "光线模块地线"),
    # 信号线
    w(12, f"{M}.GP4", f"{OLED}.CLK", "黄", 90, "3.3V 信号", g, "屏幕时钟"),
    w(13, f"{M}.GP5", f"{OLED}.DIN", "绿", 90, "3.3V 信号", g, "屏幕数据"),
    w(14, f"{M}.GP0", f"{OLED}.CS", "蓝", 90, "3.3V 信号", g, "屏幕片选"),
    w(15, f"{M}.GP20", f"{OLED}.DC", "紫", 90, "3.3V 信号", g, "屏幕 数据/命令"),
    w(16, f"{M}.GP21", f"{OLED}.RST", "白", 90, "3.3V 信号", g, "屏幕复位"),
    w(17, f"{M}.GP6", f"{CO2}.SDA", "绿", 110, "3.3V 信号", g, "I2C 数据，和 W18 拧在一起走"),
    w(18, f"{M}.GP7", f"{CO2}.SCL", "黄", 110, "3.3V 信号", g, "I2C 时钟"),
    w(19, f"{M}.GP3", f"{LIGHT}.SIG", "蓝", 110, "0-3.3V 模拟", g, "光线读数"),
    w(20, f"{M}.GP1", f"{RING}.DIN", "白", 60, "3.3V 信号", g, "灯圈数据，330 欧电阻焊在主板这头、套热缩管"),
]

extras = [
    {"what": "电源分线小板：一小块洞洞板（约 20×30 毫米），上面三条铜排：5V 排、3.3V 排、地线排（地线排至少 5 个焊点）",
     "why": "主板上 5V、3.3V、地线各只有 1 个脚，一个脚只接一根线；4 个器件都要地线、3 个要 3.3V，必须先引到分线板再分出去。"},
    {"what": "1N4007 二极管 1 个，焊在分线板 5V_IN 到 LED_5V 之间（白圈那头朝灯圈）",
     "why": "灯圈接满 5V 时，要求数据线高电平至少约 3.5V，主控只出 3.3V，会时好时坏乱闪。过一个二极管降到约 4.2V，3.3V 信号就够了，省掉电平转换芯片。"},
    {"what": "100 微法 10V 电解电容 1 个，焊在分线板 LED_5V 和地线之间（长脚接 LED_5V）",
     "why": "灯圈变色瞬间电流跳动，电容垫一下，不让屏幕和主控的电压跟着抖。"},
    {"what": "330 欧电阻 1 个，串在 W20 灯圈数据线上，靠主板一头",
     "why": "减小信号反射，保护灯圈第一颗灯的输入脚。"},
    {"what": "（视情况）4.7 千欧电阻 2 个，分别接 SDA→3.3V、SCL→3.3V",
     "why": "I2C 需要上拉。二氧化碳模块板上有没有上拉，商品页没写（unknown）。到货断电量 SDA 到 VCC 的电阻：几千欧就是有，不用加；量不通才加。"},
    {"what": "热缩管若干、线标签（打印小标签或写字的号码管）20 个",
     "why": "每根线两头贴同一个编号 W01-W20，装配和查错都按编号认线，不按颜色认。"},
]

power_items = [
    {"part_id": M, "avg_ma": 25, "peak_ma": 80, "source": "估算：不开无线时芯片约 20 多毫安（乐鑫手册量级），加板上稳压和自带小灯；实际要量"},
    {"part_id": OLED, "avg_ma": 15, "peak_ma": 30, "source": "估算：商品页没写电流（unknown），按同类 1.3 寸黑白屏点亮三行字估；全屏点亮会更高"},
    {"part_id": CO2, "avg_ma": 0.95, "peak_ma": 4.2, "source": "商品页：持续测量 950 微安，峰值 4.2 毫安"},
    {"part_id": RING, "avg_ma": 30, "peak_ma": 100, "source": "峰值取商品页“整环最大 <100 毫安”；平均按程序把亮度限在约四分之一、单色绿或橙估"},
    {"part_id": LIGHT, "avg_ma": 0.5, "peak_ma": 1, "source": "估算：光敏二极管加电阻，不到 1 毫安；商品页没写"},
]
avg = round(sum(p["avg_ma"] for p in power_items), 2)
peak = round(sum(p["peak_ma"] for p in power_items), 2)

data = {
    "mcu": {"part_id": M, "model": "微雪 ESP32-C3-Zero (ESP32-C3FH4)"},
    "pin_rules_note": "主控是 ESP32-C3，不是经典款。C3 的对应规矩：启动脚是 GPIO2、8、9；GPIO11-17 接内部存储；GPIO18、19 是 USB；ADC1 是 GPIO0-4，ADC2 只有 GPIO5；没有只能输入的脚。",
    "pins": pins,
    "unused_pins": unused,
    "wires": wires,
    "extras": extras,
    "buses": {
        "i2c": {"sda": 6, "scl": 7, "devices": [CO2], "address": "unknown（以模块资料为准，程序里先扫描一遍）"},
        "spi": {"clk": 4, "mosi": 5, "cs": 0, "dc": 20, "rst": 21, "devices": [OLED]},
        "ws2812": {"data": 1, "leds": 12, "brightness_cap": "程序限约 25%"},
        "adc": {"gpio": 3, "unit": "ADC1"},
    },
    "port_count": {
        "board_5V_pins": {"have": 1, "need_direct": 1, "ok": True},
        "board_3V3_pins": {"have": 1, "need_direct": 3, "ok": False, "fix": "分线小板"},
        "board_GND_pins": {"have": 1, "need_direct": 4, "ok": False, "fix": "分线小板"},
        "usb_c": {"have": 1, "need": 1, "ok": True, "note": "只用来供电和烧程序"},
        "free_gpio_after_use": [2, 8, 9, 10],
        "note": "主板引脚个数和排列按微雪资料记的，背面另有焊盘没算。焊之前对照板子丝印核对一遍。",
    },
    "power": {
        "items": power_items,
        "total_avg_ma": avg,
        "total_peak_ma": peak,
        "supply": "USB-C 5V，手机充电头或电脑 USB 口（至少 500 毫安）都够",
        "battery_mah": 0,
        "runtime_h": None,
        "required_h": None,
        "note": "不带电池（第 1 步定的），插着就一直工作，所以没有续航可算。没有开关，拔线就是关机；没有保护板、没有充电电路。整机约 5V × %s 毫安 ≈ %.2f 瓦，一天约 %.1f 瓦时。" % (avg, 5 * avg / 1000, 5 * avg / 1000 * 24),
        "rail_3v3_ma": {"avg": round(25 + 15 + 0.95 + 0.5, 2), "peak": round(80 + 30 + 4.2 + 1, 2),
                        "note": "主板 3.3V 稳压芯片最大能出多少电流 unknown，常见同类在几百毫安，这点负载应在余量内，到货核对。"},
    },
}

out = pathlib.Path(__file__).with_name("interface.json")
out.write_text(json.dumps(data, ensure_ascii=False, indent=1))
print(avg, peak)
