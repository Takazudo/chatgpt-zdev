#!/usr/bin/env python3
"""Build editable, unsliced H2D projects, or verify one project."""

import argparse
import hashlib
import html
import json
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path

from geometry import Part, mesh, number, pack, parse, require, turn, validate
from project import MAX_PLATES, archive, preset, write_project
from studio import run

GROUPS = ("body", "lid30", "lid50")
MATERIALS = ("board", "guard")


def load(manifest):
    src = manifest.resolve(strict=True)
    obj = parse(src.read_bytes())
    require(
        set(obj) == {"units", "items"}
        and obj["units"] == "mm"
        and isinstance(obj["items"], list)
        and obj["items"],
        "expected mm and nonempty items",
    )
    cases = defaultdict(lambda: defaultdict(list))
    seen = set()
    sources = {}
    count = 0
    for entry in obj["items"]:
        require(
            set(entry)
            == {
                "id",
                "path",
                "qty",
                "case",
                "group",
                "material",
                "support",
                "orientation",
                "protected_holes",
                "split_hints",
            },
            "wrong manifest fields",
        )
        case, key = entry["case"], entry["id"]
        require(
            all(re.fullmatch("[A-Za-z0-9][A-Za-z0-9_-]{0,47}", k) for k in (case, key))
            and key.casefold() not in seen | {"h2d"}
            and all(c == case or c.casefold() != case.casefold() for c in cases),
            "invalid or duplicate case or part ID",
        )
        seen.add(key.casefold())
        qty, group, mat = entry["qty"], entry["group"], entry["material"]
        require(
            type(qty) is int
            and 1 <= qty <= 256
            and group in GROUPS
            and mat in MATERIALS
            and type(entry["support"]) is bool,
            "invalid qty, group, material or support",
        )
        count += qty
        require(count <= 512, "too many objects")
        angle = entry["orientation"]
        require(angle == "auto" or (number(angle) and abs(angle) <= 360), "invalid XY angle")
        for k in ("protected_holes", "split_hints"):
            require(
                isinstance(entry[k], list)
                and all(
                    isinstance(s, str) and re.fullmatch("[A-Za-z0-9 .,_+()-]{1,100}", s)
                    for s in entry[k]
                ),
                "invalid hints",
            )
        raw = entry["path"]
        require(
            all(re.fullmatch("[A-Za-z0-9][A-Za-z0-9_.-]*", p) for p in raw.split("/")),
            "unsafe mesh path",
        )
        file = src.parent / raw
        require(file.resolve(strict=True) == file and file.is_file(), "expected regular local file")
        vertices, triangles = mesh(file)
        validate(vertices, triangles)
        # Re-encode input meshes to strip STL headers and keep a portable, editable source.
        entry["path"] = key + ".json"
        sources["source/" + entry["path"]] = json.dumps(
            dict(vertices=vertices, triangles=triangles)
        )
        for n in range(qty):
            name = f"{group}-{mat}-{key}.{n + 1}"
            cases[case][group, mat].append(Part(name, entry["support"], vertices, triangles, angle))
    sources["source/parts.manifest.json"] = json.dumps(obj, indent=2)
    return cases, sources


def projection(part):
    x, y = part.xy
    paths = []
    for face in part.triangles:
        pts = [part.vertices[k] for k in face]
        # Positive winding faces cover the orthographic silhouette of a closed mesh.
        if turn(*pts) > 0:
            paths.append("M" + " ".join(f"{u + x:.6f},{320 - v - y:.6f}" for u, v, _ in pts) + "Z")
    return f'<path d="{"".join(paths)}"><title>{part.name}</title></path>'


def page(case, plates, report):
    yield f"<h2>{case} · {report['studio']['status']}</h2>"
    diagnostics = report["studio"].get("diagnostics", {})
    if diagnostics:
        yield "<p>Studio diagnostics require review. See manifest.json for all details.</p><ul>"
        priority = ("zfiller", "qhull", "invalid t command")
        ordered = sorted(diagnostics, key=lambda msg: not msg.lower().startswith(priority))
        for msg in ordered[:12]:
            ids = report["studio"].get("errors_by_plate", {}).get(msg, [])
            where = f" on plates {ids}" if ids else ""
            yield f"<li>{diagnostics[msg]} × {html.escape(msg[:160])}{where}</li>"
        yield "</ul>"
    for (group, material, parts), info in zip(plates, report["plates"]):
        yield f"<h3>{info['id']} · {group} · {material}</h3>"
        if "seconds" in info:
            yield f"<p>{info['seconds']:.1f} s · {info['grams']:.2f} g · {html.escape(info['warning_message'])}</p>"
        yield '<svg width="420" viewBox="0 0 350 320" xmlns="http://www.w3.org/2000/svg">'
        yield '<rect width="350" height="320" fill="#f1f5f9"/><path fill="#fecaca" d="M0 0h25v320H0Z M145 0h111v10H145Z"/>'
        color = "#08645f" if material == "board" else "#273b83"
        yield f'<g fill="{color}">'
        for part in parts:
            yield projection(part)
        yield "</g></svg><ul>"
        for p in parts:
            yield f"<li>{p.name} · {p.angle}° · support {'on' if p.support else 'off'}</li>"
        yield "</ul>"


def build(manifest, out, studio=None):
    cases, sources = load(manifest)
    require(not out.exists() and not out.is_symlink(), "choose a fresh output directory")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        staging = Path(tmp) / "out"
        staging.mkdir()
        results = {}
        index = {"objects": 0, "plates": 0, "files": []}
        entries = {**sources, "source/h2d.json": preset()}
        pages = [
            '<!doctype html><meta charset="utf-8"><title>H2D plates</title>',
            "<h1>H2D plates</h1><p>Top view · red marks unavailable areas. Review supports and brim in Studio before printing.</p>",
        ]
        for case, buckets in cases.items():
            plates, ranges = [], {}
            for group in GROUPS:
                for mat in MATERIALS:
                    if (group, mat) in buckets:
                        first = len(plates) + 1
                        plates.extend((group, mat, p) for p in pack(buckets[group, mat]))
                        ranges[group + " " + mat] = [first, len(plates)]
            for start in range(0, len(plates), MAX_PLATES):
                chunk = plates[start:start + MAX_PLATES]
                stem = case if len(plates) <= MAX_PLATES else f"{case}.part{start // MAX_PLATES + 1:03}"
                project = staging / (stem + ".3mf")
                write_project(project, chunk)
                report = run(project, studio)
                end = start + len(chunk)
                report["ranges"] = {
                    key: [max(1, lo - start), min(hi, end) - start]
                    for key, (lo, hi) in ranges.items() if lo <= end and hi > start
                }
                count = sum(len(parts) for _, _, parts in chunk)
                index["objects"] += count
                index["plates"] += len(chunk)
                index["files"].append({
                    "case": case, "file": project.name, "case_range": [start + 1, end],
                    "plates": len(chunk), "objects": count, "sha256": report["sha256"],
                })
                for (_, _, parts), info in zip(chunk, report["plates"], strict=True):
                    for part, item in zip(parts, info["objects"], strict=True):
                        require(part.name == item["name"] and len(part.triangles) == item["triangles"],
                                "lost object")
                        item["angle"] = part.angle
                results[stem] = report
                entries[project.name] = project.read_bytes()
                pages.extend(page(stem, chunk, report))
        entries["index.json"] = json.dumps(index, indent=2)
        entries["Plates.html"] = "\n".join(pages)
        entries["manifest.json"] = json.dumps(results, indent=2, ensure_ascii=False)
        for filename, content in entries.items():
            if isinstance(content, str):
                dest = staging / filename
                dest.parent.mkdir(exist_ok=True)
                dest.write_text(content, encoding="utf8")
        archive(staging / "projects.zip", entries)
        staging.rename(out)
    return results


def validate_index(data):
    """Reject JSON type mismatches before Python can equate true, 1 and 1.0."""
    def counts(record):
        for key in ("objects", "plates"):
            value = record[key]
            require(type(value) is int and value > 0, f"invalid index {key} count")

    require(isinstance(data, dict) and set(data) == {"objects", "plates", "files"},
            "invalid index fields")
    counts(data)
    require(isinstance(data["files"], list) and data["files"], "invalid index files")
    fields = {"case", "file", "case_range", "objects", "plates", "sha256"}
    for row in data["files"]:
        require(isinstance(row, dict) and set(row) == fields, "invalid index file fields")
        counts(row)
        require(all(isinstance(row[k], str) and row[k] for k in ("case", "file", "sha256")),
                "invalid index file strings")
        require(re.fullmatch(r"[0-9a-f]{64}", row["sha256"]), "invalid index digest")
        span = row["case_range"]
        require(isinstance(span, list) and len(span) == 2
                and all(type(n) is int and n > 0 for n in span)
                and span[1] - span[0] + 1 == row["plates"] <= MAX_PLATES,
                "invalid index case_range")


def verify_set(manifest, index):
    """Derive expected membership independently of the supplied receipts."""
    supplied = parse(index.read_bytes())
    validate_index(supplied)
    with tempfile.TemporaryDirectory() as tmp:
        expected_dir = Path(tmp) / "expected"
        build(manifest, expected_dir)
        expected = parse((expected_dir / "index.json").read_bytes())
        require(supplied == expected, "index differs from source reconstruction")
        names = {row["file"] for row in expected["files"]}
        actual = {p.name for p in index.parent.iterdir() if p.suffix.lower() == ".3mf"}
        require(actual == names, "missing or unexpected project")
        for row in expected["files"]:
            path = index.parent / row["file"]
            require(path.is_file() and not path.is_symlink(), "invalid project path")
            require(hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"],
                    f"project digest mismatch: {path.name}")
    return expected


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    make = commands.add_parser("build")
    make.add_argument("--manifest", type=Path, required=True)
    make.add_argument("--out", type=Path, required=True)
    check = commands.add_parser("verify")
    check.add_argument("--project", type=Path, required=True)
    batch = commands.add_parser("verify-set")
    batch.add_argument("--manifest", type=Path, required=True)
    batch.add_argument("--index", type=Path, required=True)
    for sub in (make, check):
        sub.add_argument(
            "--studio", type=Path, help="trusted extracted Linux AppRun for Studio 02.09.02.65"
        )
    args = cli.parse_args()
    try:
        if args.command == "verify-set":
            result = verify_set(args.manifest, args.index)
        elif args.command == "build":
            result = build(args.manifest, args.out, args.studio)
        else:
            result = run(args.project, args.studio)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (
        ValueError,
        KeyError,
        IndexError,
        TypeError,
        AttributeError,
        OSError,
        ET.ParseError,
        zipfile.BadZipFile,
        subprocess.SubprocessError,
    ) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
