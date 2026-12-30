#!/usr/bin/env python3
"""Build editable, unsliced H2D projects, or verify one project."""

import argparse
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
from project import archive, preset, write_project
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
            project = staging / (case + ".3mf")
            write_project(project, plates)
            report = run(project, studio)
            report["ranges"] = ranges
            for (_, _, parts), info in zip(plates, report["plates"]):
                require(info["min_gap"] is None or info["min_gap"] >= 4 - 1e-6, "packing clearance")
                for p, item in zip(parts, info["objects"]):
                    require(
                        p.name == item["name"] and len(p.triangles) == item["triangles"],
                        "lost object",
                    )
                    item["angle"] = p.angle
            results[case] = report
            entries[project.name] = project.read_bytes()
            pages.extend(page(case, plates, report))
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


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    make = commands.add_parser("build")
    make.add_argument("--manifest", type=Path, required=True)
    make.add_argument("--out", type=Path, required=True)
    check = commands.add_parser("verify")
    check.add_argument("--project", type=Path, required=True)
    for sub in (make, check):
        sub.add_argument(
            "--studio", type=Path, help="trusted extracted Linux AppRun for Studio 02.09.02.65"
        )
    args = cli.parse_args()
    try:
        result = (
            build(args.manifest, args.out, args.studio)
            if args.command == "build"
            else run(args.project, args.studio)
        )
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
