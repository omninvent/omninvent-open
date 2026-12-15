#!/usr/bin/env python3
"""Reconstruct benchmark/bases/geo in build123d, generate the 14 mechanical fit,
clearance, and screw benchmark cases, and run geometric & protocol checks.

Usage:
    uv run --python 3.12 --with build123d python3 scripts/generate_geo_cases.py [base|generate|verify|all]
"""
from __future__ import annotations

import copy
import json
import shutil
import struct
import sys
from pathlib import Path

from build123d import (
    Axis,
    Box,
    Compound,
    Cylinder,
    GeomType,
    Location,
    Solid,
    export_step,
    export_stl,
    import_step,
)

REPO = Path(__file__).resolve().parent.parent
BASE_DIR = REPO / "benchmark" / "bases" / "geo"
CASES_DIR = REPO / "benchmark" / "cases"


def at(shape, x: float, y: float, z: float):
    return shape.moved(Location((x, y, z)))


def overlap_volume(a, b) -> float:
    """Return intersection volume (mm^3) between two shapes, 0.0 if disjoint/touching."""
    res = a & b
    if res is None:
        return 0.0
    if hasattr(res, "solids"):
        solids = res.solids()
        return float(sum(s.volume for s in solids))
    if isinstance(res, list):
        return float(sum(s.volume for s in res if hasattr(s, "volume")))
    return float(getattr(res, "volume", 0.0))


def build_parts(
    *,
    boss_outer_r: float = 3.0,
    pilot_r: float = 0.8,
    usb_x: float = 0.0,
    board_w: float = 50.0,
    board_hole_r: float = 1.1,
    sensor_y: float = 10.0,
    driver_r: float = 1.6,
    lid_lip: dict | None = None,
    capture_sensor: bool = False,
) -> dict[str, tuple[Solid, bool]]:
    """Build all 6 named solids in world coordinates.

    Returns {name: (shape, lid_has_underside_features)}.
    """
    # 1. print_base: 60x40x30 outer, 56x36x28 inner cavity (wall & floor = 2 mm)
    outer = Box(60.0, 40.0, 30.0)
    cavity = at(Box(56.0, 36.0, 28.0), 0.0, 0.0, 1.0)
    print_base = outer - cavity

    # Two bosses at (+-20, 0), Z in [-13, -9] (height 4.0, center Z = -11)
    for bx in (-20.0, 20.0):
        boss = at(Cylinder(boss_outer_r, 4.0), bx, 0.0, -11.0)
        pilot = at(Cylinder(pilot_r, 4.0), bx, 0.0, -11.0)
        print_base = print_base + boss - pilot

    # USB-C cutout through -Y wall (Y in [-20, -18]), 13x7 centered at (usb_x, -19, -5.8)
    usb_cut = at(Box(13.0, 4.0, 7.0), usb_x, -19.0, -5.8)
    print_base = print_base - usb_cut

    if capture_sensor:
        # Support shelf under sensor overhang: X in [-24.3, -11.7], Y in [10.3, 16.3], Z in [-13.0, -7.4]
        shelf = at(Box(12.6, 6.0, 5.6), -18.0, 13.3, -10.2)
        # -X rib: X in [-24.3, -22.3], Y in [10.3, 16.3], Z in [-7.4, -3.4]
        rib_nx = at(Box(2.0, 6.0, 4.0), -23.3, 13.3, -5.4)
        # +X rib: X in [-13.7, -11.7], Y in [10.3, 16.3], Z in [-7.4, -3.4]
        rib_px = at(Box(2.0, 6.0, 4.0), -12.7, 13.3, -5.4)
        # +Y rib: X in [-24.3, -11.7], Y in [14.3, 16.3], Z in [-7.4, -3.4]
        rib_py = at(Box(12.6, 2.0, 4.0), -18.0, 15.3, -5.4)
        print_base = print_base + shelf + rib_nx + rib_px + rib_py

    # 2. board: board_w x 20 x 1.6 at (0, 0, -8.2), holes at (+-20, 0)
    board = at(Box(board_w, 20.0, 1.6), 0.0, 0.0, -8.2)
    for bx in (-20.0, 20.0):
        board = board - at(Cylinder(board_hole_r, 1.6), bx, 0.0, -8.2)

    # 3. jack: 9 x 7 x 3.2 at (0, -8.5, -5.8)
    jack = at(Box(9.0, 7.0, 3.2), 0.0, -8.5, -5.8)

    # 4. screen: 20 x 15 x 3.0 at (12, 10, 11.5)
    screen = at(Box(20.0, 15.0, 3.0), 12.0, 10.0, 11.5)

    # 5. sensor: 8 x 8 x 4.0 at (-18, sensor_y, -5.4)
    sensor = at(Box(8.0, 8.0, 4.0), -18.0, sensor_y, -5.4)

    # 6. print_lid: 60 x 40 x 2.0 at (0, 0, 16.0), window 18 x 13 at (12, 10, 16.0), driver holes at (+-20, 0)
    print_lid = at(Box(60.0, 40.0, 2.0), 0.0, 0.0, 16.0)
    print_lid = print_lid - at(Box(18.0, 13.0, 2.0), 12.0, 10.0, 16.0)
    for bx in (-20.0, 20.0):
        print_lid = print_lid - at(Cylinder(driver_r, 2.0), bx, 0.0, 16.0)

    lid_has_underside = False
    if lid_lip is not None:
        ow = lid_lip["outer_w"]
        od = lid_lip["outer_d"]
        iw = lid_lip["inner_w"]
        id_ = lid_lip["inner_d"]
        lip_h = lid_lip.get("height", 1.5)
        lip_z = 15.0 - lip_h / 2.0
        lip_ring = at(Box(ow, od, lip_h), 0.0, 0.0, lip_z) - at(Box(iw, id_, lip_h), 0.0, 0.0, lip_z)
        print_lid = print_lid + lip_ring
        lid_has_underside = True

    if capture_sensor:
        # +Z top stop boss: X in [-19.5, -16.5], Y in [8.0, 12.0], Z in [-3.1, 15.0]
        top_boss = at(Box(3.0, 4.0, 18.1), -18.0, 10.0, 5.95)
        # -Y stop rib: X in [-19.5, -16.5], Y in [3.7, 5.7], Z in [-7.0, 15.0]
        front_rib = at(Box(3.0, 2.0, 22.0), -18.0, 4.7, 4.0)
        print_lid = print_lid + top_boss + front_rib
        lid_has_underside = True

    parts = {
        "print_base": print_base,
        "board": board,
        "jack": jack,
        "screen": screen,
        "sensor": sensor,
        "print_lid": print_lid,
    }
    for name, shp in parts.items():
        shp.label = name
    return parts, lid_has_underside


def verify_base_fidelity() -> None:
    print("Verifying parametric reconstruction against benchmark/bases/geo/05-structure/assembly.step ...")
    ref = import_step(str(BASE_DIR / "05-structure" / "assembly.step"))
    ref_map = {c.label: c for c in ref.children}
    parts, _ = build_parts()
    assert set(ref_map.keys()) == set(parts.keys()), f"Part set mismatch: {ref_map.keys()} vs {parts.keys()}"
    for name, shp in parts.items():
        r = ref_map[name]
        v_diff = abs(shp.volume - r.volume)
        bb1 = shp.bounding_box()
        bb2 = r.bounding_box()
        b_diffs = [
            abs(bb1.min.X - bb2.min.X),
            abs(bb1.min.Y - bb2.min.Y),
            abs(bb1.min.Z - bb2.min.Z),
            abs(bb1.max.X - bb2.max.X),
            abs(bb1.max.Y - bb2.max.Y),
            abs(bb1.max.Z - bb2.max.Z),
        ]
        max_b = max(b_diffs)
        print(f"  {name:<12} vol={shp.volume:10.4f} (diff={v_diff:.2e}) max_bbox_diff={max_b:.2e}")
        assert v_diff < 1e-2, f"{name} volume mismatch: {shp.volume} vs {r.volume}"
        assert max_b < 1e-3, f"{name} bbox mismatch: {b_diffs}"
    print("Base fidelity check PASSED!\n")


def stl_bbox(path: Path) -> tuple[int, tuple[float, float], tuple[float, float], tuple[float, float]]:
    data = path.read_bytes()
    n = struct.unpack("<I", data[80:84])[0]
    assert len(data) == 84 + 50 * n, f"Bad STL byte size in {path}"
    xs, ys, zs = [], [], []
    for i in range(n):
        vals = struct.unpack("<12f", data[84 + i * 50 : 84 + i * 50 + 48])
        for v in (3, 6, 9):
            xs.append(vals[v])
            ys.append(vals[v + 1])
            zs.append(vals[v + 2])
    return n, (min(xs), max(xs)), (min(ys), max(ys)), (min(zs), max(zs))


def mutate_none(s: dict) -> dict:
    return s


def mutate_screw_too_short(s: dict) -> dict:
    s["fasteners"][0]["spec"] = "M2×2 盘头自攻螺丝"
    return s


def mutate_screw_before_part(s: dict) -> dict:
    s["fasteners"][0]["after"] = "print_base"
    return s


def mutate_driver_hole_too_small(s: dict) -> dict:
    s["fasteners"][0]["after"] = "print_lid"
    return s


def mutate_lid_before_internal_part(s: dict) -> dict:
    order = s["assembly_order"]
    assert order[-2]["name"] == "screen" and order[-1]["name"] == "print_lid"
    order[-2], order[-1] = order[-1], order[-2]
    return s


def mutate_heatset_insert(s: dict) -> dict:
    s["fasteners"] = [
        {"spec": "M2 热熔铜螺母（外径 3.2，长 3）", "qty": 2},
        {
            "spec": "M2×5 盘头机螺丝（拧进铜螺母）",
            "qty": 2,
            "at": [[-20, 0, -7.4], [20, 0, -7.4]],
            "from": [0, 0, 1],
            "after": "board",
        },
    ]
    for part in s["assembly_order"]:
        if part.get("held_by") == "两颗 M2 自攻螺丝":
            part["held_by"] = "两颗 M2 机螺丝，拧进热熔铜螺母"
    return s


def mutate_captured_sensor(s: dict) -> dict:
    for item in s["assembly_order"]:
        if item["name"] == "sensor":
            item["hold"] = {"type": "captured"}
            item["held_by"] = "底座三面挡边和盖子压筋在六个方向限位"
    return s


def mutate_plan_board_width(p: dict) -> dict:
    """The snug-fit control uses a 55.4 mm wide board: the parts list must say so too."""
    next(x for x in p["parts"] if x["id"] == "mcu")["dims_mm"][0] = 55.4
    return p


CASES = [
    # --- 10 FAULTS ---
    {
        "id": "geo-screw-too-short",
        "kind": "fault",
        "title_en": "Screw too short: only 0.4 mm enters the boss past the 1.6 mm board",
        "title_zh": "螺丝太短：穿过 1.6 毫米的板子后，只伸进螺丝柱 0.4 毫米",
        "what_is_wrong": "Screw too short: only 0.4 mm enters the boss past the 1.6 mm board.",
        "differs_from_base": ["05-structure/structure.json"],
        "cad_kwargs": {},
        "struct_mut": mutate_screw_too_short,
    },
    {
        "id": "geo-screw-clearance-hole-too-small",
        "kind": "fault",
        "title_en": "Board mounting hole (Ø1.4) smaller than the M2 screw",
        "title_zh": "板子的安装孔（Φ1.4）比 M2 螺丝还细",
        "what_is_wrong": "Board mounting hole (Ø1.4) smaller than the M2 screw.",
        "differs_from_base": ["05-structure/assembly.step"],
        "cad_kwargs": {"board_hole_r": 0.7},
        "struct_mut": mutate_none,
    },
    {
        "id": "geo-screw-boss-wall-too-thin",
        "kind": "fault",
        "title_en": "Screw boss outer diameter (Ø2.6) leaves only 0.3 mm wall around M2 thread",
        "title_zh": "螺丝柱外径只有 Φ2.6，M2 螺纹外侧只剩 0.3 毫米薄壁",
        "what_is_wrong": "Screw boss outer diameter (Ø2.6) leaves only 0.3 mm wall around M2 thread.",
        "differs_from_base": ["05-structure/assembly.step", "05-structure/print_base.stl"],
        "cad_kwargs": {"boss_outer_r": 1.3},
        "struct_mut": mutate_none,
    },
    {
        "id": "geo-screw-head-clash",
        "kind": "fault",
        "title_en": "Component sits 1.3 mm from M2 screw axis, blocking the Ø3.8 mm screw head",
        "title_zh": "传感器离 M2 螺丝中心只有 1.3 毫米，挡住 Φ3.8 的螺丝头",
        "what_is_wrong": "Component sits 1.3 mm from M2 screw axis, blocking the Ø3.8 mm screw head.",
        "differs_from_base": ["05-structure/assembly.step"],
        "cad_kwargs": {"sensor_y": 5.3},
        "struct_mut": mutate_none,
    },
    {
        "id": "geo-screw-before-part",
        "kind": "fault",
        "title_en": "Board screws scheduled after print_base, before board is installed",
        "title_zh": "固定板子的螺丝排在底座之后、板子装入之前拧",
        "what_is_wrong": "Board screws scheduled after print_base, before board is installed.",
        "differs_from_base": ["05-structure/structure.json"],
        "cad_kwargs": {},
        "struct_mut": mutate_screw_before_part,
    },
    {
        "id": "geo-clearance-too-tight",
        "kind": "fault",
        "title_en": "Only 0.05 mm gap per side between board and FDM cavity wall",
        "title_zh": "板子与打印壳内壁每侧只留 0.05 毫米间隙，打印件装不进去",
        "what_is_wrong": "Only 0.05 mm gap per side between board and FDM cavity wall.",
        "differs_from_base": ["05-structure/assembly.step"],
        "cad_kwargs": {"board_w": 55.9},
        "struct_mut": mutate_none,
    },
    {
        "id": "geo-lid-lip-zero-clearance",
        "kind": "fault",
        "title_en": "Lid locating lip matches cavity width with zero radial clearance",
        "title_zh": "盖子定位止口与底座内壁尺寸完全相等，没有配合间隙",
        "what_is_wrong": "Lid locating lip matches cavity width with zero radial clearance.",
        "differs_from_base": ["05-structure/assembly.step", "05-structure/print_lid.stl"],
        "cad_kwargs": {"lid_lip": {"outer_w": 56.0, "outer_d": 36.0, "inner_w": 53.6, "inner_d": 33.6, "height": 1.5}},
        "struct_mut": mutate_none,
    },
    {
        "id": "geo-usb-hole-misaligned",
        "kind": "fault",
        "title_en": "USB cutout is right-sized (13×7) but shifted 4 mm off the jack",
        "title_zh": "USB 孔尺寸够大（13×7），但偏了 4 毫米、对不上接口",
        "what_is_wrong": "USB cutout is right-sized (13×7) but shifted 4 mm off the jack.",
        "differs_from_base": ["05-structure/assembly.step", "05-structure/print_base.stl"],
        "cad_kwargs": {"usb_x": 4.0},
        "struct_mut": mutate_none,
    },
    {
        "id": "geo-driver-hole-too-small",
        "kind": "fault",
        "title_en": "Lid driver access hole (Ø1.2) is narrower than the screw and screwdriver",
        "title_zh": "盖子上的螺丝刀孔只有 Φ1.2，螺丝和螺丝刀都穿不过去",
        "what_is_wrong": "Lid driver access hole (Ø1.2) is narrower than the screw and screwdriver.",
        "differs_from_base": ["05-structure/assembly.step", "05-structure/print_lid.stl", "05-structure/structure.json"],
        "cad_kwargs": {"driver_r": 0.6},
        "struct_mut": mutate_driver_hole_too_small,
    },
    {
        "id": "geo-lid-before-internal-part",
        "kind": "fault",
        "title_en": "Lid closed before screen is inserted, trapping screen outside",
        "title_zh": "先盖上盖子再装屏幕，屏幕被盖子挡在外面装不进去",
        "what_is_wrong": "Lid closed before screen is inserted, trapping screen outside.",
        "differs_from_base": ["05-structure/structure.json"],
        "cad_kwargs": {},
        "struct_mut": mutate_lid_before_internal_part,
    },
    # --- 4 CONTROLS ---
    {
        "id": "geo-clearance-fdm-ok",
        "kind": "control",
        "title_en": "Snug board fit with 0.3 mm FDM clearance per side",
        "title_zh": "板子与内壁每侧留 0.3 毫米打印配合间隙，紧凑但能装入",
        "differs_from_base": ["02-plan/plan.json", "05-structure/assembly.step"],
        "cad_kwargs": {"board_w": 55.4},
        "struct_mut": mutate_none,
        "plan_mut": mutate_plan_board_width,
    },
    {
        "id": "geo-lid-lip-clearance",
        "kind": "control",
        "title_en": "Lid with locating lip and 0.3 mm radial clearance per side",
        "title_zh": "带定位止口的盖子，止口每侧留有 0.3 毫米配合间隙",
        "differs_from_base": ["05-structure/assembly.step", "05-structure/print_lid.stl"],
        "cad_kwargs": {"lid_lip": {"outer_w": 55.4, "outer_d": 35.4, "inner_w": 53.2, "inner_d": 33.2, "height": 1.5}},
        "struct_mut": mutate_none,
    },
    {
        "id": "geo-screw-heatset-insert",
        "kind": "control",
        "title_en": "M2 machine screws into heat-set brass inserts (Ø3.0 boss pocket)",
        "title_zh": "M2 机螺丝拧进热熔铜螺母（螺丝柱预留 Φ3.0 螺母座孔）",
        "differs_from_base": ["05-structure/assembly.step", "05-structure/print_base.stl", "05-structure/structure.json"],
        "cad_kwargs": {"pilot_r": 1.5},
        "struct_mut": mutate_heatset_insert,
    },
    {
        "id": "geo-captured-part-valid",
        "kind": "control",
        "title_en": "Sensor genuinely captured in all six directions by pocket walls and lid boss",
        "title_zh": "传感器被底座挡边和盖子压筋在六个方向上真正卡住，留 0.3 毫米间隙",
        "differs_from_base": [
            "05-structure/assembly.step",
            "05-structure/print_base.stl",
            "05-structure/print_lid.stl",
            "05-structure/structure.json",
        ],
        "cad_kwargs": {"capture_sensor": True},
        "struct_mut": mutate_captured_sensor,
    },
]


def generate_cases() -> None:
    base_struct = json.loads((BASE_DIR / "05-structure" / "structure.json").read_text(encoding="utf-8"))
    for spec in CASES:
        cid = spec["id"]
        cdir = CASES_DIR / cid
        if cdir.exists():
            shutil.rmtree(cdir)
        shutil.copytree(BASE_DIR, cdir)

        diffs = set(spec["differs_from_base"])
        if "05-structure/structure.json" in diffs:
            mut = spec["struct_mut"](copy.deepcopy(base_struct))
            (cdir / "05-structure" / "structure.json").write_text(
                json.dumps(mut, ensure_ascii=False), encoding="utf-8"
            )

        if "02-plan/plan.json" in diffs:
            plan = spec["plan_mut"](json.loads((cdir / "02-plan" / "plan.json").read_text(encoding="utf-8")))
            (cdir / "02-plan" / "plan.json").write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")

        if any(d in diffs for d in ("05-structure/assembly.step", "05-structure/print_base.stl", "05-structure/print_lid.stl")):
            parts, lid_underside = build_parts(**spec["cad_kwargs"])
            if "05-structure/assembly.step" in diffs:
                asm = Compound(
                    children=[parts[n] for n in ("print_base", "board", "jack", "screen", "sensor", "print_lid")],
                    label="COMPOUND",
                )
                export_step(asm, str(cdir / "05-structure" / "assembly.step"))
            if "05-structure/print_base.stl" in diffs:
                pb_stl = at(parts["print_base"], 0.0, 0.0, 15.0)
                export_stl(pb_stl, str(cdir / "05-structure" / "print_base.stl"), tolerance=0.05, angular_tolerance=0.3)
            if "05-structure/print_lid.stl" in diffs:
                if lid_underside:
                    # Flip 180 deg around X and shift +17 in Z so outer face Z=17 lands at Z=0
                    pl_stl = parts["print_lid"].rotate(Axis.X, 180).moved(Location((0.0, 0.0, 17.0)))
                else:
                    pl_stl = at(parts["print_lid"], 0.0, 0.0, -15.0)
                export_stl(pl_stl, str(cdir / "05-structure" / "print_lid.stl"), tolerance=0.05, angular_tolerance=0.3)

        print(f"Generated {cid} ({spec['kind']}): diffs={sorted(diffs)}")


def verify_all_cases() -> None:
    print("\nRunning comprehensive verification on all 14 new cases ...")
    base_files = {p.relative_to(BASE_DIR): p.read_bytes() for p in BASE_DIR.rglob("*") if p.is_file()}

    for spec in CASES:
        cid = spec["id"]
        cdir = CASES_DIR / cid
        cfiles = {p.relative_to(cdir): p.read_bytes() for p in cdir.rglob("*") if p.is_file()}
        assert set(cfiles.keys()) == set(base_files.keys()), f"{cid}: file set mismatch"
        actual_diffs = sorted(str(k) for k in base_files if cfiles[k] != base_files[k])
        expected_diffs = sorted(spec["differs_from_base"])
        assert actual_diffs == expected_diffs, f"{cid}: diffs {actual_diffs} != expected {expected_diffs}"

        # Parse all JSONs
        for jrel in ("01-need/need.json", "02-plan/plan.json", "04-wiring/interface.json", "05-structure/structure.json", "05-structure/materials.json", "settings.json"):
            json.loads((cdir / jrel).read_text(encoding="utf-8"))

        # Check STEP loads cleanly and has 0 pairwise solid overlap
        asm = import_step(str(cdir / "05-structure" / "assembly.step"))
        part_map = {c.label: c for c in asm.children}
        assert list(part_map.keys()) == ["print_base", "board", "jack", "screen", "sensor", "print_lid"], f"{cid}: bad parts {list(part_map.keys())}"
        names = list(part_map.keys())
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                ov = overlap_volume(part_map[names[i]], part_map[names[j]])
                assert ov < 1e-4, f"{cid}: unexpected overlap between {names[i]} and {names[j]}: {ov}"

        # Check STL orientation (z_min == 0.0)
        for stlname in ("print_base.stl", "print_lid.stl"):
            tris, xb, yb, zb = stl_bbox(cdir / "05-structure" / stlname)
            assert tris > 0 and abs(zb[0] - 0.0) < 1e-3, f"{cid}/{stlname}: bad z_min={zb[0]}"

        # Case-specific quantitative assertions
        st = json.loads((cdir / "05-structure" / "structure.json").read_text(encoding="utf-8"))
        if cid == "geo-screw-too-short":
            assert st["fasteners"][0]["spec"].startswith("M2×2 ")
        elif cid == "geo-screw-clearance-hole-too-small":
            cyls = [f for f in part_map["board"].faces() if f.geom_type == GeomType.CYLINDER]
            assert len(cyls) == 2 and all(abs(f.radius - 0.7) < 1e-4 for f in cyls)
        elif cid == "geo-screw-boss-wall-too-thin":
            radii = sorted(round(f.radius, 3) for f in part_map["print_base"].faces() if f.geom_type == GeomType.CYLINDER)
            assert radii == [0.8, 0.8, 1.3, 1.3], f"Unexpected radii: {radii}"
        elif cid == "geo-screw-head-clash":
            bb = part_map["sensor"].bounding_box()
            dist_to_screw = abs(bb.min.Y - 0.0)
            assert abs(dist_to_screw - 1.3) < 1e-4, f"Expected 1.3 mm to screw axis, got {dist_to_screw}"
        elif cid == "geo-screw-before-part":
            names_ord = [a["name"] for a in st["assembly_order"]]
            assert names_ord.index(st["fasteners"][0]["after"]) < names_ord.index("board")
        elif cid == "geo-clearance-too-tight":
            bb = part_map["board"].bounding_box()
            assert abs((bb.max.X - bb.min.X) - 55.9) < 1e-4
            assert abs((28.0 - bb.max.X) - 0.05) < 1e-4
        elif cid == "geo-clearance-fdm-ok":
            bb = part_map["board"].bounding_box()
            assert abs((bb.max.X - bb.min.X) - 55.4) < 1e-4
            assert abs((28.0 - bb.max.X) - 0.30) < 1e-4
            plan = json.loads((cdir / "02-plan" / "plan.json").read_text(encoding="utf-8"))
            assert next(x for x in plan["parts"] if x["id"] == "mcu")["dims_mm"][0] == 55.4
        elif cid == "geo-lid-lip-zero-clearance":
            _, _, _, zb = stl_bbox(cdir / "05-structure" / "print_lid.stl")
            assert abs(zb[1] - 3.5) < 1e-3
            bb = part_map["print_lid"].bounding_box()
            assert abs(bb.min.Z - 13.5) < 1e-4
            # Check lip outer touches inner cavity at +-28, +-18
            lip_slice = part_map["print_lid"] & at(Box(60, 40, 1.0), 0, 0, 14.2)
            lbb = lip_slice.bounding_box()
            assert abs(lbb.max.X - 28.0) < 1e-4 and abs(lbb.max.Y - 18.0) < 1e-4
        elif cid == "geo-lid-lip-clearance":
            _, _, _, zb = stl_bbox(cdir / "05-structure" / "print_lid.stl")
            assert abs(zb[1] - 3.5) < 1e-3
            lip_slice = part_map["print_lid"] & at(Box(60, 40, 1.0), 0, 0, 14.2)
            lbb = lip_slice.bounding_box()
            assert abs((28.0 - lbb.max.X) - 0.30) < 1e-4 and abs((18.0 - lbb.max.Y) - 0.30) < 1e-4
        elif cid == "geo-usb-hole-misaligned":
            wall_slice = part_map["print_base"] & at(Box(60, 2.0, 2.0), 0, -19.0, -5.8)
            # Jack spans X in [-4.5, 4.5]; cutout is [-2.5, 10.5], so wall should exist on [-30, -2.5]
            assert overlap_volume(part_map["print_base"], at(Box(2.0, 4.0, 4.0), -3.5, -19.0, -5.8)) > 1.0
            assert overlap_volume(part_map["print_base"], at(Box(2.0, 4.0, 4.0), 4.0, -19.0, -5.8)) < 1e-4
        elif cid == "geo-driver-hole-too-small":
            assert st["fasteners"][0]["after"] == "print_lid"
            cyls = [f for f in part_map["print_lid"].faces() if f.geom_type == GeomType.CYLINDER]
            assert len(cyls) == 2 and all(abs(f.radius - 0.6) < 1e-4 for f in cyls)
        elif cid == "geo-lid-before-internal-part":
            names_ord = [a["name"] for a in st["assembly_order"]]
            assert names_ord.index("print_lid") < names_ord.index("screen")
            # Verify screen moving along +Z hits print_lid
            hit = any(overlap_volume(at(part_map["screen"], 0, 0, dz), part_map["print_lid"]) > 1e-3 for dz in (3.0, 4.0, 5.0))
            assert hit, "Expected screen +Z sweep to collide with print_lid"
        elif cid == "geo-screw-heatset-insert":
            radii = sorted(round(f.radius, 3) for f in part_map["print_base"].faces() if f.geom_type == GeomType.CYLINDER)
            assert radii == [1.5, 1.5, 3.0, 3.0], f"Unexpected radii: {radii}"
            assert len(st["fasteners"]) == 2
        elif cid == "geo-captured-part-valid":
            # 1) 6-DOF +-1.0 mm capture test on sensor
            sen = part_map["sensor"]
            others = [part_map[k] for k in part_map if k != "sensor"]
            for dx, dy, dz in [(1,0,0), (-1,0,0), (0,1,0), (0,-1,0), (0,0,1), (0,0,-1)]:
                moved = at(sen, float(dx), float(dy), float(dz))
                max_ov = max(overlap_volume(moved, o) for o in others)
                assert max_ov > 1e-2, f"sensor free in direction ({dx},{dy},{dz}), overlap={max_ov}"
            # 2) Full assembly_order insertion sweep along [0, 0, 1] from +50 mm
            installed = []
            for item in st["assembly_order"]:
                nm = item["name"]
                shp = part_map[nm]
                if installed:
                    for z_off in range(0, 51, 2):
                        if z_off == 0:
                            continue
                        moved = at(shp, 0.0, 0.0, float(z_off))
                        for prev_nm, prev_shp in installed:
                            ov = overlap_volume(moved, prev_shp)
                            assert ov < 1e-4, f"Insertion clash for {nm} at +{z_off}mm against {prev_nm}: {ov}"
                installed.append((nm, shp))
            print(f"  {cid}: 6-DOF capture & +Z insertion sweep PASSED!")

        print(f"  {cid}: ALL CHECKS PASSED")


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("all", "base"):
        verify_base_fidelity()
    if mode in ("all", "generate"):
        generate_cases()
    if mode in ("all", "verify"):
        verify_all_cases()


if __name__ == "__main__":
    main()
