"""Run an enclosure script and write the files a workshop needs.

    python scripts/export.py path/to/enclosure.py

The enclosure script must define PARTS, a list of dicts:
    {"name": "shell", "shape": <build123d shape>, "printed": True, "color": "#d9d4c7", "explode": (0, 0, 0)}
"explode" is how far (mm) the part moves when the preview slider is at 100%.

Writes next to the script, in out/:
    assembly.step      every part, named, for any CAD program
    <name>.stl         one file per printed part, for the slicer
    model.glb          the whole model, for web viewers
"""
import runpy, sys
from pathlib import Path
from build123d import Color, Compound, export_gltf, export_step, export_stl


def load(script):
    """Run the enclosure script and return its PARTS list, with defaults filled in."""
    sys.path.insert(0, str(Path(__file__).parent))          # so an enclosure script can "from shapes import ..."
    parts = runpy.run_path(str(script)).get("PARTS")
    if not parts:
        sys.exit(f"{script} must define a non-empty list called PARTS")
    for p in parts:
        p.setdefault("printed", False)
        p.setdefault("color", "#d9d4c7" if p["printed"] else "#4a6fa5")
        p.setdefault("explode", (0, 0, 0))
        p["shape"].label = p["name"]
        p["shape"].color = Color(*(int(p["color"][i:i + 2], 16) / 255 for i in (1, 3, 5)))
    return parts


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    script = Path(sys.argv[1]).resolve()
    out = script.parent / "out"
    out.mkdir(exist_ok=True)
    parts = load(script)
    assembly = Compound(children=[p["shape"] for p in parts], label="assembly")
    export_step(assembly, str(out / "assembly.step"))
    export_gltf(assembly, str(out / "model.glb"), binary=True, linear_deflection=0.2, angular_deflection=0.5)
    for p in parts:
        if p["printed"]:
            export_stl(p["shape"], str(out / f"{p['name']}.stl"), tolerance=0.05, angular_tolerance=0.3)
    box = assembly.bounding_box().size
    print(f"{len(parts)} parts, {sum(p['printed'] for p in parts)} printed, "
          f"{box.X:.0f} x {box.Y:.0f} x {box.Z:.0f} mm -> {out.name}/")


if __name__ == "__main__":
    main()
