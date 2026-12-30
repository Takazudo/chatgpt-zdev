"""Offline generation, reconstruction, geometry and invalid input checks."""

import json
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile
from pathlib import Path

from package import build as package
from validate import ROOT

SKILL = ROOT / "skills/zslice"
sys.path.insert(0, str(SKILL / "scripts"))
import geometry
import project
import studio
import zslice

sys.path.pop(0)


class ProjectTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        shutil.copytree(SKILL / "fixtures", self.root / "src")
        self.src = self.root / "src/parts.json"
        self.out = self.root / "out"
        self.manifest = json.loads(self.src.read_bytes())
        self.tile = json.loads((self.src.parent / "tile.json").read_bytes())

    def make(self):
        self.src.write_text(json.dumps(self.manifest))
        return zslice.build(self.src, self.out)

    def test_mixed_round_trip(self):
        report = self.make()["Example"]
        self.assertIn("NOT RUN", report["studio"]["status"])
        self.assertEqual(
            report["ranges"],
            {
                "body board": [1, 1],
                "body guard": [2, 2],
                "lid30 board": [3, 3],
                "lid50 board": [4, 4],
            },
        )
        self.assertEqual([len(p["objects"]) for p in report["plates"]], [2, 1, 1, 1])
        self.assertEqual((self.out / "Plates.html").read_text().count("<title>body-"), 3)
        with zipfile.ZipFile(self.out / "Example.3mf") as z:
            self.assertIn(b"encoding='utf-8'", z.read(project.MODEL))
            self.assertEqual(z.read(project.PROJECT), project.preset())
            self.assertIn(b"<Relationships xmlns=", z.read("_rels/.rels"))
            self.assertIn(b"<Types xmlns=", z.read("[Content_Types].xml"))
            self.assertEqual(
                json.loads(z.read(project.PROJECT))["physical_extruder_map"], ["1", "0"]
            )
        out2 = self.root / "rebuilt"
        zslice.build(self.out / "source/parts.manifest.json", out2)
        self.assertEqual(
            (self.out / "projects.zip").read_bytes(), (out2 / "projects.zip").read_bytes()
        )
        with zipfile.ZipFile(out2 / "projects.zip") as z:
            self.assertIsNone(z.testzip())
            self.assertFalse(any(f.endswith(".gcode") for f in z.namelist()))
        with self.assertRaisesRegex(ValueError, "fresh"):
            self.make()

    def test_packaged_commands(self):
        package(self.root / "package.zip")
        with zipfile.ZipFile(self.root / "package.zip") as z:
            z.extractall(self.root)
        skill = self.root / "z-dev-flow/skills/zslice"
        cli = [sys.executable, str(skill / "scripts/zslice.py")]
        subprocess.run(
            cli
            + ["build", "--manifest", str(skill / "fixtures/parts.json"), "--out", str(self.out)],
            check=True,
            stdout=subprocess.DEVNULL,
            cwd=self.root,
        )
        result = subprocess.check_output(
            cli + ["verify", "--project", str(self.out / "Example.3mf")], cwd=self.root
        )
        self.assertEqual(len(json.loads(result)["plates"]), 4)

    def large_board(self, qty):
        self.manifest["items"] = self.manifest["items"][:1]
        self.manifest["items"][0]["qty"] = qty
        self.src.write_text(json.dumps(self.manifest))
        tile = json.loads((SKILL / "fixtures/tile.json").read_text())
        tile["vertices"] = [[x * 6, y * 13.8, z] for x, y, z in tile["vertices"]]
        (self.src.parent / "tile.json").write_text(json.dumps(tile))

    def test_packaged_split_boundaries(self):
        package(self.root / "package.zip")
        with zipfile.ZipFile(self.root / "package.zip") as z:
            z.extractall(self.root)
        cli = [sys.executable, str(self.root / "z-dev-flow/skills/zslice/scripts/zslice.py")]
        for qty, sizes in [(36, [36]), (37, [36, 1]), (72, [36, 36]), (73, [36, 36, 1])]:
            self.large_board(qty)
            out = self.root / str(qty)
            subprocess.check_call(cli + ["build", "--manifest", self.src, "--out", out],
                                  stdout=subprocess.DEVNULL)
            index = json.loads(subprocess.check_output(
                cli + ["verify-set", "--manifest", self.src, "--index", out / "index.json"]))
            self.assertEqual([r["plates"] for r in index["files"]], sizes)
            self.assertEqual((index["objects"], index["plates"]), (qty, qty))
            names = []
            for i, row in enumerate(index["files"], 1):
                stem = "Example" if qty == 36 else f"Example.part{i:03}"
                self.assertEqual(row["file"], stem + ".3mf")
                report = json.loads(subprocess.check_output(
                    cli + ["verify", "--project", out / row["file"]]))
                self.assertEqual(report["sha256"], row["sha256"])
                names.extend(o["name"] for plate in report["plates"] for o in plate["objects"])
            self.assertEqual(names, [f"body-board-panel.{i+1}" for i in range(qty)])

            if qty == 37:
                index["files"][1]["plates"] = True
                (out / "index.json").write_text(json.dumps(index))
                bad = subprocess.run(
                    cli + ["verify-set", "--manifest", self.src, "--index", out / "index.json"],
                    capture_output=True, check=False,
                )
                self.assertEqual(bad.returncode, 2)
                self.assertIn(b"invalid index plates count", bad.stderr)

    def test_strict_index_types(self):
        self.large_board(1)
        self.make()
        path = self.out / "index.json"
        data = json.loads(path.read_text())
        self.assertEqual(zslice.verify_set(self.src, path), data)
        row = data["files"][0]
        span = row["case_range"]
        for record, key in [(data, "objects"), (data, "plates"), (row, "objects"),
                            (row, "plates"), (span, 0), (span, 1)]:
            for bad in (True, False, 1.0, 1.5, "1", None, [], {}, 0, -1):
                with self.subTest(key=key, bad=bad), self.assertRaisesRegex(ValueError, "index"):
                    record[key] = bad
                    path.write_text(json.dumps(data))
                    zslice.verify_set(self.src, path)
            record[key] = 1

    def test_index_structure(self):
        self.large_board(1)
        self.make()
        data = json.loads((self.out / "index.json").read_text())
        row = data["files"][0]
        for bad in (None, [], {}, dict(data, extra=0), dict(data, files=None),
                    dict(data, files=[]), dict(data, files={}), dict(data, files=[None])):
            with self.assertRaisesRegex(ValueError, "index"):
                zslice.validate_index(bad)
        for bad in ({}, dict(row, extra=0), dict(row, case=True), dict(row, file=[]),
                    dict(row, sha256=1), dict(row, sha256="bad"), dict(row, case_range="11"),
                    dict(row, case_range=[1]), dict(row, case_range=[1, 1, 1])):
            with self.assertRaisesRegex(ValueError, "index"):
                zslice.validate_index(dict(data, files=[bad]))

    def test_reject_oversized_project(self):
        self.large_board(37)
        parts = zslice.load(self.src)[0]["Example"]["body", "board"]
        plates = [("body", "board", p) for p in geometry.pack(parts)]
        path = self.root / "oversized.3mf"
        with self.assertRaisesRegex(ValueError, "1–36"):
            project.write_project(path, plates)
        with patch.object(project, "MAX_PLATES", 37):
            project.write_project(path, plates)
        with self.assertRaisesRegex(ValueError, "1–36"):
            studio.run(path)
        with self.assertRaisesRegex(ValueError, "1–36"):
            project.write_project(path, [])

    def test_set_must_match_original(self):
        self.large_board(37)
        self.make()
        index = self.out / "index.json"
        first, second = sorted(self.out.glob("*.3mf"))
        alias = self.out / "duplicate.3mf"
        shutil.copy(first, alias)
        with self.assertRaisesRegex(ValueError, "unexpected"):
            zslice.verify_set(self.src, index)
        alias.unlink()
        second.unlink()
        with self.assertRaisesRegex(ValueError, "missing"):
            zslice.verify_set(self.src, index)
        shutil.copy(first, second)
        with self.assertRaisesRegex(ValueError, "digest"):
            zslice.verify_set(self.src, index)
        data = json.loads(index.read_bytes())
        data["files"][1] = data["files"][0]
        index.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "index"):
            zslice.verify_set(self.src, index)

    def test_preview_diagnostics_are_bounded(self):
        messages = {str(i): 1 for i in range(20)}
        messages.update({"ZFiller <test>": 2, "Qhull": 4, "Invalid T command (T1001)": 6})
        report = {"studio": {"status": "sliced", "diagnostics": messages,
                             "errors_by_plate": {"ZFiller <test>": [6]}}, "plates": []}
        preview = "".join(zslice.page("case", [], report))
        self.assertIn("ZFiller &lt;test&gt; on plates [6]", preview)
        self.assertIn("Qhull", preview)
        self.assertIn("T1001", preview)
        self.assertEqual(preview.count("<li>"), 12)

    def test_multiple_cases_support_and_rotation(self):
        self.manifest["items"][0].update(case="Second", support=True, orientation=90)
        report = self.make()
        self.assertEqual(set(report), {"Example", "Second"})
        item = report["Second"]["plates"][0]["objects"][0]
        self.assertTrue(item["support"])
        self.assertAlmostEqual(item["bbox"][3], 20)
        self.assertEqual(item["bbox"][2], 0)

    def test_stl(self):
        faces = self.tile["triangles"]
        data = b"private".ljust(80, b"\0") + struct.pack("<I", len(faces))
        ascii_data = ["solid test"]
        for face in faces:
            points = [self.tile["vertices"][i] for i in face]
            data += struct.pack("<12fH", 0, 0, 0, *sum(points, []), 0)
            ascii_data.extend(["facet normal 0 0 0", "outer loop"])
            ascii_data.extend("vertex " + " ".join(map(str, p)) for p in points)
            ascii_data.extend(["endloop", "endfacet"])
        ascii_data.append("endsolid test")
        (self.src.parent / "a.stl").write_bytes(data)
        (self.src.parent / "b.stl").write_text("\n".join(ascii_data))
        for n, key in enumerate(("a", "b")):
            self.manifest["items"][n]["path"] = key + ".stl"
        self.make()
        self.assertNotIn(b"private", (self.out / "source/panel.json").read_bytes())

    def test_bad_inputs(self):
        for change in [
            dict(path="../file.stl"),
            dict(path="/file.stl"),
            dict(qty=True),
            dict(qty=0),
            dict(support=1),
            dict(material="pla"),
            dict(id="rail"),
            dict(case="a/b"),
            dict(group="lid"),
            dict(orientation=float("nan")),
            dict(protected_holes="hole"),
            dict(command="print"),
            dict(id="h2d"),
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.manifest = json.loads((SKILL / "fixtures/parts.json").read_bytes())
                self.manifest["items"][0].update(change)
                self.make()
            self.assertFalse(self.out.exists())

    def test_oversized_and_open_mesh(self):
        for v in self.tile["vertices"]:
            v[0] *= 10
        tile = self.src.parent / "tile.json"
        tile.write_text(json.dumps(self.tile))
        with self.assertRaisesRegex(ValueError, "cannot fit"):
            self.make()
        self.tile["triangles"].pop()
        tile.write_text(json.dumps(self.tile))
        with self.assertRaisesRegex(ValueError, "open"):
            self.make()

    def test_diagonal_nesting(self):
        parts = []
        for i, (w, h) in enumerate([(400, 16), (300, 24), (15, 15), (15, 15)]):
            vertices = [(x * w / 50, y * h / 20, z - 7) for x, y, z in self.tile["vertices"]]
            parts.append(geometry.Part(str(i), False, vertices, self.tile["triangles"], "auto"))
        (plate,) = geometry.pack(parts)
        self.assertEqual([p.angle for p in plate], [45, 45, 0, 0])
        self.assertGreaterEqual(geometry.gap(plate[0].poly, plate[1].poly), 3.999999)
        self.assertTrue(all(min(v[2] for v in p.vertices) == 0 for p in plate))

    def test_tab_and_support(self):
        points = [(110, 290), (140, 290), (140, 318), (110, 318)]
        self.assertTrue(geometry.safe(points))
        self.assertFalse(geometry.safe(geometry.hull(points + [(145, 316)])))
        self.assertFalse(geometry.safe(geometry.hull(points + [(110, 319)])))
        self.assertEqual(
            geometry.gap(points, geometry.hull([(100, 300), (150, 300), (130, 303)])), 0
        )
        safe = "G1 X100 Y280\n; FEATURE: Support\n; LINE_WIDTH: 0.6\nG1 X110 Y280 E1"
        self.assertEqual(studio.check_paths(safe), {"Support": 1})
        with self.assertRaisesRegex(ValueError, "brim clearance"):
            studio.check_paths(safe.replace("Support", "Brim") + "\nG1 X150 Y315 E1")

    def test_placement_checks_after_matching_assembly_change(self):
        self.make()
        with zipfile.ZipFile(self.out / "Example.3mf") as z:
            entries = {name: z.read(name) for name in z.namelist()}
        for x, reason in ((26, "outside printable area"), (27, "clearance")):
            bad = dict(entries)
            for key in (project.MODEL, project.CONFIG):
                old = b'1 27 298.0 0"'
                self.assertIn(old, bad[key])
                bad[key] = bad[key].replace(old, f'1 {x} 2 0"'.encode())
            path = self.root / f"moved-{x}.3mf"
            project.archive(path, bad)
            with self.assertRaisesRegex(ValueError, reason):
                project.verify(path)

    def test_project_mutations(self):
        self.make()
        path = self.out / "Example.3mf"
        with zipfile.ZipFile(path) as z:
            entries = {name: z.read(name) for name in z.namelist()}
        for i, (file, old, new) in enumerate(
            [
                (project.PROJECT, b'"Manual"', b'"Auto"'),
                (project.PROJECT, b'"post_process": []', b'"post_process": ["bad"]'),
                (project.MODEL, b"utf-8", b"utf8"),
                (
                    project.MODEL,
                    b"<resources>",
                    b'<metadata name="Designer">hidden</metadata><resources>',
                ),
                (project.MODEL, b"<resources>", b"<!-- hidden --><resources>"),
                (project.MODEL, b'objectid="2"', b'objectid="4"'),
                (project.MODEL, b'x="50.0"', b'x="500.0"'),
                (project.CONFIG, b'key="object_id" value="4"', b'key="object_id" value="2"'),
                (project.CONFIG, b"<model_instance>", b"<model_instance/><model_instance>"),
                (project.CONFIG, b'key="object_id"', b'key="missing_id"'),
                (project.CONFIG, b'value="2 2"', b'value="1 1"'),
                (project.CONFIG, b"body board 1", b"body guard 1"),
                (project.CONFIG, b'object_id="2"', b'object_id="999"'),
                (project.CONFIG, b'part id="1"', b'part id="3"'),
            ]
        ):
            changed = self.root / f"bad{i}.3mf"
            self.assertIn(old, entries[file])
            project.archive(changed, {**entries, file: entries[file].replace(old, new, 1)})
            with self.subTest(change=old), self.assertRaises((ValueError, KeyError)):
                project.verify(changed)
        project.archive(self.root / "extra.3mf", {**entries, "../hidden.txt": b""})
        with self.assertRaises(ValueError):
            project.verify(self.root / "extra.3mf")
        path.write_bytes(path.read_bytes()[:-32])
        with self.assertRaises((zipfile.BadZipFile, ValueError)):
            project.verify(path)
