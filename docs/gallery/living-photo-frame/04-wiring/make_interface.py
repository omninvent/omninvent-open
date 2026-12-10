"""Builds interface.json for the Living Photo Frame and logs step-4 choices."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

B = "esp32_s3_lcd4"
X = "io_expander"
P = "pir"
S = "setup_button"

iface = {
    "mcu": {
        "part_id": B,
        "model": "Waveshare ESP32-S3-LCD-4 (ESP32-S3-WROOM-1-N16R8, 480x480 RGB screen, microSD, USB-C)",
        "pin_source": "Board maker's public pin list and demo code (V4.0 board): the screen uses GPIO 1-3, 5, 8-14, 17, 18, 21, 38-42, 45-48. The microSD slot uses GPIO 1, 2, 4. CAN uses GPIO 0 and 6. RS485 uses GPIO 43 and 44. USB uses GPIO 19 and 20. The I2C bus is GPIO 15 (SDA) and GPIO 7 (SCL). No spare GPIO is confirmed on any plug. Only the I2C plug is confirmed for add-ons. Older board versions may differ.",
    },
    "pins": [
        {"gpio": 15, "dir": "io", "to_part": "aux", "to_pin": "io_expander.SDA", "signal": "I2C data",
         "note": "Goes to the small I2C add-on board (PCF8574 type). That board is an extra small part, bought with the supplies (see extras). Shared bus. The board's own helper chip (address 0x24) and clock chip (0x51) already use it. The add-on board is set to 0x20, so there is no clash. Reached through the board's I2C plug."},
        {"gpio": 7, "dir": "out", "to_part": "aux", "to_pin": "io_expander.SCL", "signal": "I2C clock",
         "note": "Goes to the same add-on board. Shared bus, 400 kHz. Reached through the board's I2C plug."},
    ],
    "expander_pins": [
        {"expander_pin": "P0", "dir": "in", "to_part": P, "to_pin": "OUT", "signal": "Motion detected (high = someone there)",
         "note": "Not on a main-chip pin. Goes to add-on pin P0 through a 4.7k/10k resistor divider. The program reads it about 20 times a second over I2C."},
        {"expander_pin": "P1", "dir": "in", "to_part": "aux", "to_pin": "setup_button.1", "signal": "Setup button (low = pressed)",
         "note": "Not on a main-chip pin. The button is an extra small part, bought with the supplies (see extras). That add-on pin has its own weak pull-up, so no extra resistor is needed."},
    ],
    "wires": [
        {"from": B + ".I2C_3V3", "to": X + ".VCC", "color": "orange", "length_mm": 100, "voltage": "3.3V",
         "note": "Power for the add-on board. Confirm the I2C plug carries 3.3 V on the real board before wiring."},
        {"from": B + ".I2C_GND", "to": X + ".GND", "color": "black", "length_mm": 100, "voltage": "0V"},
        {"from": B + ".I2C_SDA", "to": X + ".SDA", "color": "blue", "length_mm": 100, "voltage": "3.3V"},
        {"from": B + ".I2C_SCL", "to": X + ".SCL", "color": "yellow", "length_mm": 100, "voltage": "3.3V"},
        {"from": B + ".5V", "to": P + ".VCC", "color": "red", "length_mm": 90, "voltage": "5V",
         "note": "The sensor needs 5 V. Which board pad gives 5 V is unknown. Find the USB 5 V point on the board's wiring diagram first. Do not use the VIN terminal unless it is confirmed to carry 5 V on USB power."},
        {"from": B + ".GND", "to": P + ".GND", "color": "black", "length_mm": 90, "voltage": "0V"},
        {"from": P + ".OUT", "to": "divider.R1_in", "color": "green", "length_mm": 80, "voltage": "5V logic (about 4 V high)"},
        {"from": "divider.mid", "to": X + ".P0", "color": "green", "length_mm": 20, "voltage": "3.3V logic (about 2.7 V high)"},
        {"from": "divider.R2_low", "to": X + ".GND", "color": "black", "length_mm": 20, "voltage": "0V"},
        {"from": X + ".P1", "to": S + ".1", "color": "white", "length_mm": 120, "voltage": "3.3V"},
        {"from": S + ".2", "to": X + ".GND", "color": "black", "length_mm": 120, "voltage": "0V"},
    ],
    "extras": [
        {"what": "I2C input add-on board, PCF8574 type (8 inputs/outputs), address set to 0x20. Price: unknown (not in the checked parts list).",
         "why": "The screen board has no spare pins on any plug. Its I2C plug is the only confirmed way in. This small board gives the motion sensor and the setup button their own inputs. It adds cost to a parts list that is already over the limit."},
        {"what": "Two resistors: 4.7k (sensor output to P0) and 10k (P0 to ground). Price: unknown, a few cents.",
         "why": "The sensor runs on 5 V and its output is about 4 V when it sees someone. The add-on board runs on 3.3 V and can be damaged above about 3.8 V. The divider brings 4 V down to about 2.7 V, still clearly read as 'on' (the helper needs about 2.3 V). Even a full 5 V signal comes out at only 3.4 V, which is still safe."},
        {"what": "6x6 mm push button for setup, behind the brass cap on the back. Price: unknown (no public price found).",
         "why": "The frame shape from step 3 has a setup button on the back. The board's own BOOT button shares a pin with the CAN port, and where it sits is unknown."},
        {"what": "A 5 V tap for the motion sensor (wire to the board's USB 5 V). Location: unknown.",
         "why": "The sensor's maker lists 5 V only. The I2C plug is 3.3 V. The exact 5 V point must be found on the board's wiring diagram."},
    ],
    "power": {
        "items": [
            {"part_id": B, "avg_ma_known": False, "peak_ma_known": False,
             "note": "Unknown. The maker does not publish it. The screen backlight and Wi-Fi use the most. Measure with a USB power meter. It is left out of the total below, so the total is NOT the real draw."},
            {"part_id": P, "avg_ma": 0.05, "peak_ma_known": False,
             "note": "Standby 50 uA from the maker's page. Peak not listed."},
            {"part_id": X, "avg_ma_known": False, "peak_ma_known": False,
             "note": "Not checked. Chips of this type draw very little compared with the screen board."},
            {"part_id": S, "avg_ma": 0, "peak_ma": 0,
             "note": "Draws a tiny current only while pressed (about 0.03 mA through the helper's weak pull-up)."},
        ],
        "battery_mah": 0,
        "runtime_h": 0,
        "required_h": 0,
        "supply": "USB-C, 5 V wall charger, 2 A (2000 mA) suggested",
        "known_avg_ma_total": 0.05,
        "note": "No battery, by design: the frame is always plugged in. So battery, runtime and required runtime are all 0, and there is nothing to run out. The real check is whether a 5 V / 2 A charger covers the screen board's draw. That draw is unknown, so this is not confirmed yet. Measure it once a board is in hand.",
    },
}

with open(os.path.join(HERE, "interface.json"), "w") as f:
    json.dump(iface, f, indent=1)

dpath = os.path.join(ROOT, "decisions.json")
with open(dpath) as f:
    dec = json.load(f)
dec = [d for d in dec if d.get("step") != 4]
dec += [
    {"step": 4,
     "question": "The screen board has no free pins on its plugs. How do the motion sensor and setup button connect?",
     "options": ["Small I2C add-on board (PCF8574 type) on the board's I2C plug",
                 "Solder a wire to the chip module's GPIO16 pad (looks unused, not confirmed)",
                 "Use the board's own BOOT button and skip the separate button"],
     "chosen": "Small I2C add-on board (PCF8574 type) on the board's I2C plug",
     "why": "The I2C plug is the only add-on connection the maker confirms. No soldering on the tiny chip module. Downside: one more small part, price unknown, on a parts list already over the limit.",
     "auto": True},
    {"step": 4,
     "question": "The motion sensor needs 5 V and its output is about 4 V. How do we protect the 3.3 V parts?",
     "options": ["Two-resistor divider (4.7k + 10k)", "Level-shifter board", "Run the sensor at 3.3 V"],
     "chosen": "Two-resistor divider (4.7k + 10k)",
     "why": "Cheapest and simplest for one signal going one way. Running at 3.3 V is not supported: the maker lists 5 V only.",
     "auto": True},
]
with open(dpath, "w") as f:
    json.dump(dec, f, indent=1, ensure_ascii=False)
print("ok")
