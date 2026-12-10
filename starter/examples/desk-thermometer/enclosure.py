"""Desk thermometer enclosure. Millimetres. Origin at the centre of the shell; +z is up, -y is the front (USB side).
Build it:  python scripts/export.py examples/desk-thermometer/enclosure.py"""
from build123d import Box, Cylinder
from shapes import at, lipped_lid, rounded_shell

# --- numbers you are meant to change -------------------------------------------------
W, D, H, WALL = 60, 46, 28, 2          # shell outside width, depth, height; wall and floor thickness
CORNER = 7                             # radius of the rounded corners
LID_T = 2                              # lid thickness
MCU = (18, 23.5, 1.6)                  # controller board; USB-C at the front edge
JACK = (9, 7.3, 3.2)                   # USB-C socket on the board
OLED = (33, 33.5, 1.6)                 # screen board
OLED_HOLES = (28, 28.5)                # spacing of its four mounting holes
OLED_Y, OLED_Z = 2, 10                 # screen centre in y; underside of its board
SHT = (19, 16, 3)                      # sensor breakout, lying flat at the back
LID_POSTS = [(-25, 0), (25, 0)]        # two posts that take the lid screws
PILOT, CLEAR = 1.6, 2.4                # hole an M2 self-tapping screw bites into; hole it passes through

FLOOR, TOP = -H / 2 + WALL, H / 2      # top face of the floor; top rim of the shell
OLED_POSTS = [(sx * OLED_HOLES[0] / 2, OLED_Y + sy * OLED_HOLES[1] / 2) for sx in (-1, 1) for sy in (-1, 1)]

# --- bought parts, drawn as blocks at their outside size -------------------------------
jack_z = FLOOR + MCU[2] + JACK[2] / 2
mcu = at(Box(*MCU), 0, -D / 2 + WALL + MCU[1] / 2, FLOOR + MCU[2] / 2) + at(Box(*JACK), 0, -D / 2 + WALL + JACK[1] / 2, jack_z)

oled = at(Box(*OLED), 0, OLED_Y, OLED_Z + OLED[2] / 2) + at(Box(27, 19, 1.6), 0, OLED_Y + 2, OLED_Z + OLED[2] + 0.8)
for x, y in OLED_POSTS:
    oled -= at(Cylinder(CLEAR / 2, OLED[2]), x, y, OLED_Z + OLED[2] / 2)

sht = at(Box(*SHT), 0, 12, FLOOR + SHT[2] / 2)

# --- printed parts ---------------------------------------------------------------------
shell = rounded_shell(W, D, H, WALL, CORNER)
for x, y in LID_POSTS:                                   # full-height posts for the lid screws
    shell = shell + at(Cylinder(3, H - WALL), x, y, WALL / 2) - at(Cylinder(PILOT / 2, 12), x, y, TOP - 6)
for x, y in OLED_POSTS:                                  # standoffs that carry the screen
    h = OLED_Z - FLOOR
    shell = shell + at(Cylinder(2.5, h), x, y, FLOOR + h / 2) - at(Cylinder(PILOT / 2, 8), x, y, OLED_Z - 4)
shell -= at(Box(13, WALL + 2, 7), 0, -D / 2 + WALL / 2, jack_z)          # USB-C opening, sized for the plug body
for x in (-4, 0, 4):
    shell -= at(Box(2, WALL + 2, 6), x, D / 2 - WALL / 2, FLOOR + 4)     # vent slots behind the sensor

lid = at(lipped_lid(W, D, LID_T, CORNER, WALL), 0, 0, TOP + LID_T / 2) - at(Box(24, 13, LID_T), 0, OLED_Y + 2, TOP + LID_T / 2)   # window over the glass
for x, y in LID_POSTS:
    lid -= at(Cylinder(CLEAR / 2, LID_T), x, y, TOP + LID_T / 2)
    lid -= at(Cylinder(3.4, 2), x, y, TOP - 1)                    # the lip steps around the screw posts

# --- what the tools read ---------------------------------------------------------------
PARTS = [
    {"name": "shell", "shape": shell, "printed": True, "color": "#e8e4d8", "finish": "matte"},
    {"name": "sht30", "shape": sht, "color": "#7a4fa3", "finish": "pcb", "explode": (0, 0, 16)},
    {"name": "mcu", "shape": mcu, "color": "#22262b", "finish": "pcb", "explode": (0, 0, 16)},
    {"name": "oled", "shape": oled, "color": "#1f4f86", "finish": "pcb", "explode": (0, 0, 34)},
    {"name": "lid", "shape": lid, "printed": True, "color": "#2f8f57", "finish": "matte", "explode": (0, 0, 52)},
]
