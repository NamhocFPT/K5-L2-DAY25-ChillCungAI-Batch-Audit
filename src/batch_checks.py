"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
The starter ships three box rules from Day 24 and ONE lot rule (median box base per class).
The other lot rules, and the thresholds, are the group's work: write them from audit_plan.md.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes):
        self.lot_dir = Path(lot_dir)
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}
        self._local = {}

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in(self, box):
        pts, u, v = self.footprint(box)
        return pts[(u <= box["l"] / 2) & (v <= box["w"] / 2) & (abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        """5th percentile of the ring 0–4 m around the footprint, or None when the ring is too sparse."""
        pts, u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = pts[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def local(self, box, margin=1.5):
        """Points within the footprint grown by `margin` m and above the ground, cached per box."""
        key = id(box)
        if key not in self._local:
            pts, u, v = self.footprint(box)
            keep = (u <= box["l"] / 2 + margin) & (v <= box["w"] / 2 + margin)
            keep &= np.abs(pts[:, 2] - box["z"]) <= box["h"] / 2 + 0.6
            ground = self.ground_z(box)
            floor = (ground if ground is not None else base(box)) + 0.25
            local = pts[keep]
            self._local[key] = local[local[:, 2] > floor]
        return self._local[key]

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


# ---- Box rules (Day 24). Each returns a list of E codes. ----

def rule_base(box, ctx):
    ground = ctx.ground_z(box)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


def rule_points_outside(box, ctx):
    # E7 hint: the object's points sit mostly outside the box although many points are nearby.
    near = ctx.local(box)
    if len(near) < 30:
        return []
    return ["E7"] if len(ctx.points_in(box)) < 0.25 * len(near) else []


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----
# Thresholds below were set from the spread of the six lots (see ket-qua/script_note.md).
# A class is only judged with enough boxes: one odd class of 5-10 boxes is a single-box issue.

MIN_N = 20          # boxes of a class needed before a class-wide flag
BASE_TOL = 0.30     # m, |median(base - ground)| above this is L-Z (natural spread 0.03-0.21)
LOW_TOL = 0.20      # m, |median(base - lowest points in box)| must also exceed this (natural -0.18..0.03)
YAW_REV_RATE = 0.60  # share of Cyclists reversed vs nearest Car (natural 0-48 %)
YAW_MIN_PAIRS = 8
XY_MIN_SHIFT = 0.25  # m, best horizontal shift that a lot must agree on across classes
XY_MIN_GAIN = 0.25   # relative gain in points inside the boxes after that shift
SHIFT_GRID = np.round(np.arange(-0.8, 0.81, 0.1), 2)


def _median(values):
    return round(float(statistics.median(values)), 3)


def _classes(lot, min_n):
    groups = {}
    for b in lot:
        groups.setdefault(b["label"], []).append(b)
    return {cls: g for cls, g in groups.items() if len(g) >= min_n}


def _angle(a, b):
    d = abs(a - b) % math.tau
    return min(d, math.tau - d)


def _base_minus_lowest(box, ctx):
    """Box base minus the lowest LiDAR points under the footprint (where wheels or feet touch),
    or None with too few points. Unlike ground_z it does not look at the ring around the box,
    so a cyclist on a raised kerb is measured against the kerb, not the road beside it."""
    pts, u, v = ctx.footprint(box)
    keep = (u <= box["l"] / 2) & (v <= box["w"] / 2)
    keep &= (pts[:, 2] > base(box) - 1.0) & (pts[:, 2] < box["z"] + box["h"] / 2)
    z = pts[keep, 2]
    return base(box) - float(np.percentile(z, 2)) if len(z) >= 20 else None


def batch_rule_base(lot, ctx):
    """L-Z: median of (box base - local ground) per class, checked two ways:
    against the ground ring around the box (ctx.ground_z) and against the lowest points inside
    the box. A class is flagged only when both agree, so a raised kerb next to the road
    (Cyclist on a sidewalk) is not mistaken for a floating box (REF_BASE kept as a third view)."""
    evidence, flagged = {}, []
    for cls, group in _classes(lot, 5).items():
        dev = [base(b) - g for b in group if (g := ctx.ground_z(b)) is not None]
        if len(dev) < 5:
            continue
        key = cls.lower()
        med = _median(dev)
        low = [d for b in group if (d := _base_minus_lowest(b, ctx)) is not None]
        med_low = _median(low) if len(low) >= 5 else None
        evidence[f"base_minus_ground_{key}"] = med
        evidence[f"base_minus_diem_thap_{key}"] = med_low
        evidence[f"median_base_{key}"] = _median([base(b) for b in group])
        evidence[f"ref_base_{key}"] = REF_BASE.get(cls)
        evidence[f"n_{key}"] = len(dev)
        both = med_low is None or (abs(med_low) > LOW_TOL and med_low * med > 0)
        if len(group) >= MIN_N and abs(med) > BASE_TOL and both:
            flagged.append(cls)
            evidence[f"de_xuat_dz_{key}"] = round(-med, 2)
    if flagged:
        evidence["class_loi"] = flagged
    return {"flag": bool(flagged), "type": "L-Z" if flagged else "L-NONE", "evidence": evidence}


def batch_rule_size(lot, ctx):
    """L-SIZE: median l/w/h per class against Table 4.3, plus share of boxes inside the table.
    Flag a class when at least two of its median dimensions fall outside the table."""
    evidence, flagged = {}, []
    for cls, group in _classes(lot, 5).items():
        key = cls.lower()
        med = {k: _median([b[k] for b in group]) for k in "lwh"}
        inside = sum(all(lo <= b[k] <= hi for k, (lo, hi) in zip("lwh", SIZES[cls])) for b in group)
        out = [k for k, (lo, hi) in zip("lwh", SIZES[cls]) if not lo <= med[k] <= hi]
        evidence[f"median_lwh_{key}"] = [med["l"], med["w"], med["h"]]
        evidence[f"ti_le_trong_bang_{key}"] = round(inside / len(group), 2)
        if out:
            evidence[f"ngoai_bang_{key}"] = out
        if len(group) >= MIN_N and len(out) >= 2:
            flagged.append(cls)
    if flagged:
        evidence["class_loi"] = flagged
    return {"flag": bool(flagged), "type": "L-SIZE" if flagged else "L-NONE", "evidence": evidence}


def _best_shift(group, ctx):
    """Horizontal shift (dx, dy) on a 0.1 m grid that puts the most LiDAR points inside the boxes."""
    total = np.zeros((len(SHIFT_GRID), len(SHIFT_GRID)))
    for b in group:
        pts = ctx.local(b)
        if not len(pts):
            continue
        c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
        zin = np.abs(pts[:, 2] - b["z"]) <= b["h"] / 2
        px, py = pts[zin, 0] - b["x"], pts[zin, 1] - b["y"]
        for i, dx in enumerate(SHIFT_GRID):
            for j, dy in enumerate(SHIFT_GRID):
                u, v = c * (px - dx) + s * (py - dy), -s * (px - dx) + c * (py - dy)
                total[i, j] += np.count_nonzero((np.abs(u) <= b["l"] / 2) & (np.abs(v) <= b["w"] / 2))
    zero = len(SHIFT_GRID) // 2
    i, j = np.unravel_index(np.argmax(total), total.shape)
    return float(SHIFT_GRID[i]), float(SHIFT_GRID[j]), total[zero, zero], total[i, j]


def batch_rule_xy(lot, ctx):
    """L-XY: for each class, find the shift that best fits the LiDAR points. Every class moved the
    same way by >= 0.25 m with a clear gain means the whole lot is offset, not a few boxes."""
    evidence, shifts = {}, {}
    for cls, group in _classes(lot, 5).items():
        dx, dy, before, after = _best_shift(group, ctx)
        gain = (after - before) / max(before, 1)
        key = cls.lower()
        evidence[f"dich_tot_nhat_{key}"] = [dx, dy]
        evidence[f"tang_diem_trong_box_{key}"] = round(gain, 2)
        if math.hypot(dx, dy) >= XY_MIN_SHIFT and gain >= XY_MIN_GAIN:
            shifts[cls] = (dx, dy)
    # A size error also makes a shift look good for that one class, so require two classes to agree.
    agree = [c for c in shifts if sum(math.hypot(shifts[c][0] - o[0], shifts[c][1] - o[1]) <= 0.25
                                      for o in shifts.values()) >= 2]
    flag = len(agree) >= 2
    if flag:
        evidence["class_loi"] = agree
        evidence["de_xuat_dx_dy"] = [round(_median([shifts[c][0] for c in agree]), 2),
                                     round(_median([shifts[c][1] for c in agree]), 2)]
    return {"flag": flag, "type": "L-XY" if flag else "L-NONE", "evidence": evidence}


def batch_rule_yaw_cyclist(lot, ctx):
    """L-YAW (signal only): Cyclists heading against the nearest Car within 8 m. Perpendicular
    pairs (crossing) are left out. Confirm on camera at least twice before calling it."""
    same = rev = perp = 0
    for b in lot:
        if b["label"] != "Cyclist":
            continue
        cars = [o for o in ctx.neighbors(b, 8.0) if o["label"] == "Car"]
        if not cars:
            continue
        o = min(cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
        a = _angle(o["yaw"], b["yaw"])
        if a > math.radians(135):
            rev += 1
        elif a < math.radians(45):
            same += 1
        else:
            perp += 1
    pairs = same + rev
    rate = round(rev / pairs, 2) if pairs else None
    flag = pairs >= YAW_MIN_PAIRS and rate >= YAW_REV_RATE
    evidence = {"cyclist_nguoc_car": rev, "cyclist_cung_chieu_car": same, "cyclist_vuong_goc": perp,
                "ti_le_nguoc": rate, "can_xem_camera": flag}
    return {"flag": flag, "type": "L-YAW" if flag else "L-NONE", "evidence": evidence}


def batch_rule_yaw_axis(lot, ctx):
    """L-YAW (rotation other than 180°): heading against the main axis of the Car's points.
    PCA only gives the axis, so this catches a 90° turn, not a head-tail flip."""
    diffs = []
    for b in lot:
        if b["label"] != "Car":
            continue
        pts = ctx.local(b)
        pts = pts[np.abs(pts[:, 2] - b["z"]) <= b["h"] / 2]
        if len(pts) < 60:
            continue
        xy = pts[:, :2] - pts[:, :2].mean(0)
        w, v = np.linalg.eigh(np.cov(xy.T))
        if w[1] < 2 * w[0]:
            continue
        t = _angle(math.atan2(v[1, 1], v[0, 1]), b["yaw"]) % math.pi
        diffs.append(math.degrees(min(t, math.pi - t)))
    med = _median(diffs) if diffs else None
    flag = len(diffs) >= MIN_N and med > 30
    return {"flag": flag, "type": "L-YAW" if flag else "L-NONE",
            "evidence": {"car_lech_truc_diem_deg": med, "n_car_pca": len(diffs)}}


def batch_rule_ecodes(lot, ctx):
    """No flag of its own: share of boxes per E code, to compare lots. Box rules are re-run here
    so the numbers sit in the report next to the lot rules."""
    counts, n = {}, len(lot)
    for b in lot:
        for rule in (rule_base, rule_size, rule_points, rule_points_outside):
            for code in rule(b, ctx):
                counts[code] = counts.get(code, 0) + 1
    return {"flag": False, "type": "L-NONE",
            "evidence": {f"ti_le_{k}": round(v / n, 3) for k, v in sorted(counts.items())} | {"n_box": n}}


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2)))
    return rows


def run(lots):
    box_rules = [(n, f) for n, f in globals().items() if n.startswith("rule_") and callable(f)]
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    report, flags, table, metrics = [], [], [], {}
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes)
        for box in boxes:
            for rule_name, rule in box_rules:
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name)
                             for code in rule(box, ctx))
        entries, all_evidence = [], {}
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            evidence = result.get("evidence", {})
            all_evidence.update({k: v for k, v in evidence.items() if k != "class_loi"})
            if result.get("flag"):
                entries.append({"lot": name, "flag": True, "type": result["type"],
                                "evidence": evidence, "rule": rule_name})
        metrics[name] = all_evidence
        report.extend(entries or [{"lot": name, "flag": False, "type": "L-NONE", "evidence": all_evidence}])
        table.extend(class_table(name, boxes))
    add_other_lots(report, metrics)
    return report, flags, table


def add_other_lots(report, metrics):
    """Next to each number in the evidence, put the median of the same number over the other lots."""
    for entry in report:
        others = {}
        for key, value in entry["evidence"].items():
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                continue
            rest = [m[key] for lot, m in metrics.items() if lot != entry["lot"]
                    and isinstance(m.get(key), (int, float)) and not isinstance(m.get(key), bool)]
            if rest:
                others[key] = round(float(statistics.median(rest)), 3)
        if others:
            entry["evidence"]["trung_vi_lo_khac"] = others


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base")
    for row in table:
        print(" | ".join(map(str, row)))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
