"""Read Studio results and check private support and brim paths, without printing."""

import hashlib
import math
import re
import subprocess
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

from geometry import parse, require, safe
from project import CONFIG, PROJECT, metadata, preset, verify, xml

VERSION = "02.09.02.65"


def check_paths(data):
    # For each extruded line or arc, bound its whole sweep plus half the line width.
    feature = ""
    x = y = width = None
    counts = Counter()
    for line in data.splitlines():
        if line.startswith("; FEATURE: "):
            feature = line[11:].strip()
        elif line.startswith("; LINE_WIDTH: "):
            width = float(line.split(":")[1])
        elif line.startswith(("G0 ", "G1 ", "G2 ", "G3 ")):
            v = {k: float(n) for k, n in re.findall(r" ([XYEIJ])([-+.0-9]+)", line.split(";")[0])}
            px, py = x, y
            x, y = v.get("X", x), v.get("Y", y)
            if not (
                feature.startswith(("Support", "Brim", "Skirt"))
                and v.get("E", 0) > 0
                and ("X" in v or "Y" in v)
            ):
                continue
            require(width and width > 0 and None not in (px, py, x, y), "missing extrusion context")
            points = [(px, py), (x, y)]
            if line.startswith(("G2 ", "G3 ")):
                cx, cy = px + v["I"], py + v["J"]
                r = math.hypot(px - cx, py - cy)
                direction = 1 if line.startswith("G3 ") else -1
                start = math.atan2(py - cy, px - cx)
                sweep = (direction * (math.atan2(y - cy, x - cx) - start)) % math.tau or math.tau
                for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
                    if (direction * (a - start)) % math.tau <= sweep:
                        points.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            margin = width / 2
            lo, hi = min(p[0] for p in points) - margin, max(p[0] for p in points) + margin
            bottom, top = min(p[1] for p in points) - margin, max(p[1] for p in points) + margin
            require(
                safe([(lo, bottom), (hi, bottom), (hi, top), (lo, top)]),
                "support or brim clearance requires review",
            )
            counts[feature] += 1
    return dict(counts)


def inspect_run(plates, directory, export):
    result = parse((directory / "result.json").read_bytes())
    sliced = result["sliced_plates"]
    require(
        result["return_code"] == 0
        and result["error_string"] == "Success."
        and len(plates) == len(sliced),
        "Studio failed or omitted plates",
    )
    log = (directory / "studio.log").read_text(errors="replace")
    require("Current BambuStudio Version " + VERSION in log, "wrong Studio version")
    diagnostics = Counter()
    current_plate = None
    log_plates = {}
    for line in log.splitlines():
        if found := re.search(r"start Print::process for partplate (\d+)", line):
            current_plate = int(found[1])
        if re.search(r"\[(warning|error|fatal)\]|qhull precision", line, re.I):
            message = line.split("] ")[-1].strip().split("/")[0]
            diagnostics[message] += 1
            if current_plate and "[error]" in line:
                log_plates.setdefault(message, set()).add(current_plate)
            require(
                not re.search(
                    r"overlap|cantilever|wrong filament|out of bed|path conflict", message, re.I
                ),
                "Studio flagged a layout or mapping error",
            )
    with zipfile.ZipFile(export) as audit:
        cfg = parse(audit.read(PROJECT))
        required = parse(preset())
        for key in (
            "filament_map",
            "filament_nozzle_map",
            "filament_map_mode",
            "physical_extruder_map",
            "nozzle_diameter",
            "filament_settings_id",
            "printer_settings_id",
            "print_settings_id",
        ):
            require(cfg[key] == required[key], f"Studio changed {key}")
        output = xml(audit.read(CONFIG)).findall("plate")
        require(len(output) == len(plates), "wrong exported plate count")
        for plate, actual, stored in zip(plates, sliced, output):
            m = metadata(stored)
            require(
                m["filament_map_mode"] == "Manual"
                and m["filament_maps"] == "2 2"
                and m["plater_name"] == plate["label"]
                and int(m["plater_id"]) == plate["id"]
                and actual["id"] == plate["id"],
                "Studio plate mismatch",
            )
            expected = {p["name"]: p for p in plate["objects"]}
            require(
                len(actual["objects"]) == len(expected)
                and {p["name"] for p in actual["objects"]} == expected.keys(),
                "Studio object mismatch",
            )
            for obj in actual["objects"]:
                part = expected[obj["name"]]
                require(
                    obj["triangle_count"] == part["triangles"]
                    and all(
                        abs(obj["bbox"][k] - n) < 0.001
                        for k, n in zip(("x", "y", "z", "width", "depth", "height"), part["bbox"])
                    ),
                    "Studio mesh mismatch",
                )
            require(
                actual["triangle_count"] == sum(p["triangles"] for p in expected.values()),
                "Studio triangle count mismatch",
            )
            (filament,) = actual["filaments"]
            require(
                filament["id"] == 1
                and filament["filament_id"] == "GFA00"
                and 0 < filament["total_used_g"] < math.inf
                and 0 < actual["total_predication"] < math.inf,
                "unexpected filament or metrics",
            )
            data = audit.read(f"Metadata/plate_{plate['id']}.gcode").decode()
            paths = check_paths(data)
            if any(
                k.startswith(("Support", "Brim", "Skirt")) for k in actual["feature_type_times"]
            ):
                require(paths, "missing support or brim paths")
            plate.update(
                seconds=actual["total_predication"],
                grams=filament["total_used_g"],
                filament="GFA00",
                warning_message=actual["warning_message"],
                paths=paths,
            )
            require(
                not actual["warning_message"],
                "Studio warning on plate "
                + str(plate["id"])
                + " "
                + str(actual["warning_message"])
                + " — inspect and correct before delivery",
            )
    return dict(
        status="sliced",
        version=VERSION,
        diagnostics=dict(diagnostics),
        errors_by_plate={key: sorted(value) for key, value in log_plates.items()},
    )


def run(project, studio=None):
    plates = verify(project)
    report = dict(
        sha256=hashlib.sha256(project.read_bytes()).hexdigest(),
        plates=plates,
        studio={"status": "NOT RUN — unverified"},
    )
    if not studio:
        return report
    app = studio.resolve(strict=True)
    for path, expected in [
        (app, "eaf5a1c6ff4f0d49d6e0c0bacf106309daa2c822ca1ebe8739067699e6cdaef4"),
        (
            app.parent / "bin/bambu-studio",
            "0166f591215fa071a52a84b38f23a5490b9fd54ff4d7f331089dbb85621fc5f1",
        ),
    ]:
        require(
            hashlib.sha256(path.read_bytes()).hexdigest() == expected, "wrong Studio executable"
        )
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        prefix = ["xvfb-run", "-a", str(app)]
        help_text = subprocess.check_output(prefix + ["--help"], cwd=folder)
        require(b"BambuStudio-02.09.02.65:" in help_text, "wrong Studio help")
        (folder / "data").mkdir()
        command = prefix + [
            "--debug",
            "4",
            "--arrange",
            "0",
            "--orient",
            "0",
            "--datadir",
            str(folder / "data"),
            "--slice",
            "0",
            "--export-3mf",
            "audit.3mf",
            str(project.resolve()),
        ]
        with (folder / "studio.log").open("wb") as log:
            completed = subprocess.run(
                command, check=False, cwd=folder, stdout=log, stderr=subprocess.STDOUT
            )
        if completed.returncode:
            path = folder / "result.json"
            reason = parse(path.read_bytes())["error_string"] if path.exists() else "no result.json"
            raise ValueError(f"Studio exited {completed.returncode}: {reason}")
        report["studio"] = inspect_run(plates, folder, folder / "audit.3mf")
    return report
