"""Shapes that make an enclosure look like a product instead of a box. Millimetres, centred on the origin.

    from shapes import at, rounded_box, rounded_shell, lipped_lid, wedge_shell

Every function returns a build123d shape you can add to, cut from and move like any other.
"""
from build123d import Axis, Box, Location, Plane, Polyline, chamfer, extrude, fillet, make_face


def at(shape, x, y, z):
    """The shape, moved."""
    return shape.moved(Location((x, y, z)))


def rounded_box(w, d, h, r=6, top=0, bottom=0):
    """A box with rounded vertical corners (r). top rounds the upper rim; bottom chamfers the lower rim."""
    b = Box(w, d, h)
    if r:
        b = fillet(b.edges().filter_by(Axis.Z), min(r, w / 2 - 0.1, d / 2 - 0.1))
    if top:
        b = fillet(b.edges().group_by(Axis.Z)[-1], top)
    if bottom:
        b = chamfer(b.edges().group_by(Axis.Z)[0], bottom)
    return b


def rounded_shell(w, d, h, wall=2, r=6, bottom=0.8):
    """An open-topped shell with rounded corners and a floor one wall thick."""
    inner = rounded_box(w - 2 * wall, d - 2 * wall, h - wall, max(r - wall, 0.5))
    return rounded_box(w, d, h, r, bottom=bottom) - at(inner, 0, 0, wall / 2)


def lipped_lid(w, d, t=2, r=6, wall=2, lip=1.6, gap=0.2, top=0.8):
    """A lid that matches rounded_shell: a plate with a soft top edge and a lip that drops inside the walls.
    The plate is centred on the origin; the lip hangs below it."""
    iw, idp, ir = w - 2 * wall - 2 * gap, d - 2 * wall - 2 * gap, max(r - wall, 0.5)
    ring = rounded_box(iw, idp, lip, ir) - rounded_box(iw - 2.4, idp - 2.4, lip, max(ir - 1.2, 0.3))
    return rounded_box(w, d, t, r, top=min(top, t - 0.2)) + at(ring, 0, 0, -(t + lip) / 2)


def wedge_shell(w, d, h_back, h_front, wall=2, r=3):
    """A solid desk wedge: tall at the back (+y), low at the front, so a screen on the slope faces the user.
    Hollow it by cutting a pocket from below or behind for your parts."""
    profile = make_face(Polyline((-d / 2, 0), (d / 2, 0), (d / 2, h_back), (-d / 2, h_front), close=True))
    body = extrude(Plane.YZ * profile, w / 2, both=True)
    if r:
        body = fillet(body.edges().filter_by(Axis.X), r)
    return at(body, 0, 0, -h_back / 2)
