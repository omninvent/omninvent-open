"""Dial lamp enclosure. Millimetres. Origin at the centre of the underside; +z is up, -y is the front (USB side).
Build it:  python scripts/export.py examples/dial-lamp/enclosure.py"""
from build123d import Box, Cylinder, Location

at = lambda shape, x, y, z: shape.moved(Location((x, y, z)))
tube = lambda r_out, r_in, h, z: at(Cylinder(r_out, h) - Cylinder(r_in, h), 0, 0, z + h / 2)   # a ring standing on height z

# --- numbers you are meant to change -------------------------------------------------
R, WALL, BASE_H = 45, 2, 30            # outside radius, wall and floor thickness, height of the base cup
LEDGE_Z, LEDGE_W = 20, 6               # top of the ledge the deck rests on; how far it reaches inward
DECK_T = 2                             # deck thickness
RING = (34, 26.5, 3.2)                 # LED ring: outer radius, inner radius, thickness with LEDs
ENC_BODY, ENC_BUSH, ENC_SHAFT = (12, 12, 6.5), (3.5, 5), (3, 15)   # encoder body; bushing (radius, length); shaft (radius, length)
MCU, JACK = (18, 23.5, 1.6), (9, 7.3, 3.2)   # controller board and its USB-C socket
DOME_H, DOME_T = 6, 1.6                # diffuser height above the base rim; thickness of its top
FIT = 0.2                              # gap for the press fit between diffuser lip and base
KNOB = (10, 12)                        # knob radius and height
SCREWS = [(-40, 0), (40, 0)]           # deck screws into the ledge
PILOT, CLEAR = 1.6, 2.4                # hole an M2 self-tapping screw bites into; hole it passes through

DECK_Z = LEDGE_Z + DECK_T              # top face of the deck

# --- bought parts, drawn as simple solids at their outside size ------------------------
front = -(R - WALL) + 1                # board's front edge, just inside the curved wall
jack_z = WALL + MCU[2] + JACK[2] / 2
mcu = at(Box(*MCU), 0, front + MCU[1] / 2, WALL + MCU[2] / 2) + at(Box(*JACK), 0, front + JACK[1] / 2 - 1, jack_z)

ring = tube(RING[0], RING[1], RING[2], DECK_Z)

encoder = (at(Box(*ENC_BODY), 0, 0, LEDGE_Z - ENC_BODY[2] / 2)
           + at(Cylinder(*ENC_BUSH), 0, 0, LEDGE_Z + ENC_BUSH[1] / 2)
           + at(Cylinder(*ENC_SHAFT), 0, 0, LEDGE_Z + ENC_BUSH[1] + ENC_SHAFT[1] / 2))
shaft_top = LEDGE_Z + ENC_BUSH[1] + ENC_SHAFT[1]

# --- printed parts ---------------------------------------------------------------------
base = at(Cylinder(R, BASE_H), 0, 0, BASE_H / 2) - at(Cylinder(R - WALL, BASE_H - WALL), 0, 0, WALL + (BASE_H - WALL) / 2)
base += tube(R - WALL, R - WALL - LEDGE_W, 4, LEDGE_Z - 4)                       # ledge
for x, y in SCREWS:
    base -= at(Cylinder(PILOT / 2, 4), x, y, LEDGE_Z - 2)
base -= at(Box(13, 8, 7), 0, -R + 2, jack_z)                                      # USB-C opening, sized for the plug body

deck = at(Cylinder(R - WALL - 0.3, DECK_T), 0, 0, LEDGE_Z + DECK_T / 2)
deck -= at(Cylinder(ENC_BUSH[0] + 0.2, DECK_T), 0, 0, LEDGE_Z + DECK_T / 2)       # the encoder's nut clamps it here
deck -= at(Box(8, 4, DECK_T), 0, RING[1] - 4, LEDGE_Z + DECK_T / 2)               # slot for the ring's wires
for x, y in SCREWS:
    deck -= at(Cylinder(CLEAR / 2, DECK_T), x, y, LEDGE_Z + DECK_T / 2)

top = BASE_H + DOME_H
diffuser = (tube(R, R - WALL, DOME_H, BASE_H)                                     # outer skirt, sits on the base rim
            + at(Cylinder(R, DOME_T), 0, 0, top - DOME_T / 2)                     # the glowing face
            + tube(R - WALL - FIT, R - WALL - FIT - 1.5, 3, BASE_H - 3))          # lip that presses into the base
diffuser -= at(Cylinder(ENC_SHAFT[0] + 1, DOME_T), 0, 0, top - DOME_T / 2)        # the shaft comes through here

knob_z = top + 1
knob = at(Cylinder(*KNOB), 0, 0, knob_z + KNOB[1] / 2) - at(Cylinder(ENC_SHAFT[0] + 0.1, shaft_top - knob_z + 1), 0, 0, knob_z + (shaft_top - knob_z + 1) / 2)

# --- what the tools read ---------------------------------------------------------------
PARTS = [
    {"name": "base", "shape": base, "printed": True, "color": "#2e2c27", "finish": "matte"},
    {"name": "mcu", "shape": mcu, "color": "#3b6ea5", "finish": "pcb", "explode": (0, 0, 0)},
    {"name": "deck", "shape": deck, "printed": True, "color": "#d9d4c7", "finish": "matte", "explode": (0, 0, 28)},
    {"name": "encoder", "shape": encoder, "color": "#b8bcc2", "finish": "metal", "explode": (0, 0, 28)},
    {"name": "ring", "shape": ring, "color": "#f2c14e", "finish": "pcb", "explode": (0, 0, 46)},
    {"name": "diffuser", "shape": diffuser, "printed": True, "color": "#f6f3ea", "clear": True, "explode": (0, 0, 70)},
    {"name": "knob", "shape": knob, "printed": True, "color": "#2f8f57", "finish": "gloss", "explode": (0, 0, 92)},
]
