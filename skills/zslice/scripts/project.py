"""Small, allowlisted H2D profile of 3MF. Never extract input archives."""

import hashlib
import math
import re
import stat
import uuid
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from geometry import EPS, bounds, gap, hull, parse, require, safe, validate

ASSET = Path(__file__).resolve().parents[1] / "assets/h2d.json"
DIGEST = "16b2ece3f819bd41f4c3a58d4b0c7b7a29e526c68e0d663249405c7a4899702f"
MODEL = "3D/3dmodel.model"
PROJECT = "Metadata/project_settings.config"
CONFIG = "Metadata/model_settings.config"
CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
PROD = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
IDENTITY = "1 0 0 0 1 0 0 0 1"
MATRIX = "1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"
OPC = {
    "_rels/.rels": b"""<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>""",
    "[Content_Types].xml": b"""<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
<Default Extension="png" ContentType="image/png"/>
<Default Extension="gcode" ContentType="text/x.gcode"/>
</Types>""",
}


def preset():
    raw = ASSET.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == DIGEST, "changed H2D template")
    return raw


def grid(i, count):
    width = math.ceil(math.sqrt(count))
    return (i % width) * 420, -(i // width) * 384


def meta(parent, **attrs):
    for key, value in attrs.items():
        ET.SubElement(parent, "metadata", key=key, value=value)


MAX_PLATES = 36  # Studio 02.09.02.65 limit per project


def check_count(plates):
    require(1 <= len(plates) <= MAX_PLATES, f"expected 1–36 plates, got {len(plates)}")


def write_project(path, plates):
    check_count(plates)
    root = ET.Element(
        "model",
        {
            "xmlns": CORE,
            "xmlns:p": PROD,
            "unit": "millimeter",
            "xml:lang": "en-US",
            "requiredextensions": "p",
            "xmlns:BambuStudio": "http://schemas.bambulab.com/package/2021",
        },
    )
    ET.SubElement(root, "metadata", name="Application").text = "BambuStudio-02.08.02.61"
    ET.SubElement(root, "metadata", name="BambuStudio:3mfVersion").text = "1"
    resources = ET.SubElement(root, "resources")
    config = ET.Element("config")
    assembly = ET.Element("assemble")
    next_id = 1

    def node(parent, tag, **attrs):
        key = f"{path.stem}/{tag}/{next_id}"
        attrs["p:UUID"] = str(uuid.uuid5(uuid.NAMESPACE_URL, key))
        return ET.SubElement(parent, tag, attrs)

    build = node(root, "build")
    for i, (group, material, parts) in enumerate(plates):
        dx, dy = grid(i, len(plates))
        plate = ET.Element("plate")
        label = f"{group} {material} {i + 1}"
        meta(
            plate,
            plater_id=str(i + 1),
            plater_name=label,
            locked="false",
            filament_map_mode="Manual",
            filament_maps="2 2",
        )
        for part in parts:
            mid = str(next_id)
            mesh = ET.SubElement(node(resources, "object", id=mid, type="model"), "mesh")
            vs = ET.SubElement(mesh, "vertices")
            for x, y, z in part.vertices:
                ET.SubElement(vs, "vertex", x=str(x), y=str(y), z=str(z))
            ts = ET.SubElement(mesh, "triangles")
            for a, b, c in part.triangles:
                ET.SubElement(ts, "triangle", v1=str(a), v2=str(b), v3=str(c))
            next_id += 1
            oid = str(next_id)
            obj = node(resources, "object", id=oid, type="model")
            node(
                ET.SubElement(obj, "components"),
                "component",
                objectid=mid,
                transform=IDENTITY + " 0 0 0",
            )
            x, y = part.xy
            transform = f"{IDENTITY} {x + dx} {y + dy} 0"
            node(build, "item", objectid=oid, transform=transform, printable="1")
            ET.SubElement(
                assembly,
                "assemble_item",
                object_id=oid,
                instance_id="0",
                transform=transform,
                offset="0 0 0",
            )
            settings = ET.SubElement(config, "object", id=oid)
            meta(settings, name=part.name, extruder="1")
            if part.support:
                meta(settings, enable_support="1")
            meta(
                ET.SubElement(settings, "part", id=mid, subtype="normal_part"),
                name=part.name,
                matrix=MATRIX,
            )
            meta(
                ET.SubElement(plate, "model_instance"),
                object_id=oid,
                instance_id="0",
                identify_id=mid,
            )
            next_id += 1
        config.append(plate)
    config.append(assembly)
    members = {**OPC, PROJECT: preset()}
    for name, tree in ((MODEL, root), (CONFIG, config)):
        members[name] = ET.tostring(tree, encoding="utf-8", xml_declaration=True)
    archive(path, members)


def archive(path, members):
    with zipfile.ZipFile(path, "x") as out:
        for filename, data in sorted(members.items()):
            out.writestr(zipfile.ZipInfo(filename), data, compress_type=zipfile.ZIP_DEFLATED)


def xml(raw):
    require(
        b"<!" not in raw and b"\0" not in raw and b"<?" not in raw.split(b"?>", 1)[-1],
        "hidden XML content",
    )
    require(
        not raw.startswith(b"<?")
        or re.match(
            rb"<\?xml version=[\x27\x22]1.0[\x27\x22] encoding=[\x27\x22]utf-8[\x27\x22]\?>",
            raw,
            re.I,
        ),
        "unexpected XML declaration",
    )
    return ET.fromstring(raw)


def read(path):
    with path.open("rb") as stream:
        require(stream.read(4) == b"PK\x03\x04", "invalid ZIP header")
        stream.seek(-22, 2)
        require(stream.read(4) == b"PK\x05\x06", "invalid or hidden ZIP trailer")
    with zipfile.ZipFile(path) as z:
        require(
            not z.comment
            and len(z.infolist()) == 5
            and set(z.namelist()) == {*OPC, MODEL, PROJECT, CONFIG},
            "unsafe archive inventory",
        )
        for entry in z.infolist():
            require(
                entry.file_size <= 256_000_000
                and not entry.comment
                and not entry.extra
                and entry.orig_filename == entry.filename
                and stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG),
                "unsafe member",
            )
        require(z.testzip() is None, "CRC error")
        require(parse(z.read(PROJECT)) == parse(preset()), "unexpected settings or nozzle mapping")
        for name, expected in OPC.items():
            raw = z.read(name)
            a, b = xml(raw), xml(expected)
            require(
                b"<" + b.tag.split("}")[1].encode() + b" xmlns=" in raw
                and [
                    (x.tag, x.attrib, (x.text or "").strip(), (x.tail or "").strip())
                    for x in a.iter()
                ]
                == [(x.tag, x.attrib, "", "") for x in b.iter()],
                "invalid OPC namespace or target",
            )
        root, config = xml(z.read(MODEL)), xml(z.read(CONFIG))
    uid = "{" + PROD + "}UUID"
    uuids = set()
    for e in root.iter():
        require(e.tag.startswith("{" + CORE + "}"), "unexpected model namespace")
        e.tag = e.tag.split("}")[1]
        if e.tag in ("object", "component", "build", "item"):
            key = uuid.UUID(e.attrib.pop(uid))
            require(key not in uuids, "duplicate UUID")
            uuids.add(key)
    return root, config


def shape(e, attrs="", children=""):
    require(
        set(e.attrib) == set(attrs.split())
        and all(c.tag in children.split() for c in e)
        and not (e.tail or "").strip()
        and not (e.text or "").strip(),
        f"unexpected {e.tag} content",
    )


def one(e, tag):
    found = e.findall(tag)
    require(len(found) == 1, f"expected one {tag}")
    return found[0]


def mapping(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate identifier or metadata")
    return result


def metadata(e):
    for x in e.findall("metadata"):
        shape(x, "key value")
    return mapping([(x.attrib["key"], x.attrib["value"]) for x in e.findall("metadata")])


def indexed(e, tag, key):
    return mapping([(x.attrib[key], x) for x in e.findall(tag)])


def transform(e):
    values = list(map(float, e.attrib["transform"].split()))
    require(
        len(values) == 12
        and values[:9] == list(map(int, IDENTITY.split()))
        and values[-1] == 0
        and all(map(math.isfinite, values)),
        "unexpected transform",
    )
    return values[9:11]


def geometry(obj):
    mesh = one(obj, "mesh")
    shape(mesh, "", "vertices triangles")
    result = []
    for tag, attrs, cast in [("vertex", "x y z", float), ("triangle", "v1 v2 v3", int)]:
        parent = one(mesh, "vertices" if tag == "vertex" else "triangles")
        shape(parent, "", tag)
        rows = []
        for row in parent:
            shape(row, attrs)
            rows.append(tuple(cast(row.attrib[k]) for k in attrs.split()))
        result.append(rows)
    validate(*result)
    return result


def verify(path):
    root, config = read(path)
    require(
        root.tag == "model"
        and root.get("unit") == "millimeter"
        and root.get("requiredextensions") == "p"
        and root.get("{http://www.w3.org/XML/1998/namespace}lang") == "en-US"
        and config.tag == "config",
        "invalid project",
    )
    shape(
        root,
        "unit requiredextensions {http://www.w3.org/XML/1998/namespace}lang",
        "metadata resources build",
    )
    fields = mapping([(e.attrib["name"], e.text or "") for e in root.findall("metadata")])
    for e in root.findall("metadata"):
        require(
            not len(e) and set(e.attrib) == {"name"} and not (e.tail or "").strip(),
            "hidden metadata",
        )
    require(
        fields.pop("Application") == "BambuStudio-02.08.02.61"
        and fields.pop("BambuStudio:3mfVersion") == "1",
        "invalid version",
    )
    for key, value in fields.items():
        require(
            (
                key
                in (
                    "Copyright",
                    "Description",
                    "Designer",
                    "DesignerCover",
                    "License",
                    "Origin",
                    "ProfileCover",
                    "ProfileDescription",
                    "ProfileTitle",
                )
                and not value
            )
            or (
                key in ("CreationDate", "ModificationDate")
                and re.fullmatch(r"\d{4}-\d\d-\d\d", value)
            )
            or (key == "Title" and re.fullmatch(r"[A-Za-z0-9-]+ Boards \+ Guards", value)),
            "hidden metadata",
        )
    shape(config, "", "object plate assemble")
    resources, build, assembly = one(root, "resources"), one(root, "build"), one(config, "assemble")
    shape(resources, "", "object")
    shape(build, "", "item")
    shape(assembly, "", "assemble_item")
    objects = indexed(resources, "object", "id")
    for key, obj in objects.items():
        require(
            re.fullmatch("[1-9][0-9]*", key) and obj.get("type") == "model" and len(obj) == 1,
            "invalid object",
        )
        shape(obj, "id type", "mesh components")
    items = indexed(build, "item", "objectid")
    instances = indexed(assembly, "assemble_item", "object_id")
    settings = indexed(config, "object", "id")
    require(items and items.keys() == instances.keys() == settings.keys(), "missing build object")
    assigned, names, used, identifiers = set(), set(), set(), set()
    plates = config.findall("plate")
    check_count(plates)
    result = []
    for i, plate in enumerate(plates):
        shape(plate, "", "metadata model_instance")
        m = metadata(plate)
        label = m.pop("plater_name")
        require(
            re.fullmatch(
                r"(body|lid30|lid50) (board|guard)s?( - [1-9]\d* pcs? -)? " + str(i + 1),
                label,
                re.I,
            )
            and m
            == dict(
                plater_id=str(i + 1),
                locked="false",
                filament_map_mode="Manual",
                filament_maps="2 2",
            ),
            "invalid plate mapping",
        )
        dx, dy = grid(i, len(plates))
        parts, polygons, gaps = [], [], []
        for instance in plate.findall("model_instance"):
            shape(instance, "", "metadata")
            ref = metadata(instance)
            oid, ident = ref.pop("object_id"), ref.pop("identify_id")
            require(
                ref == {"instance_id": "0"}
                and oid not in assigned
                and ident not in identifiers
                and ident.isdecimal(),
                "duplicate or invalid assignment",
            )
            assigned.add(oid)
            identifiers.add(ident)
            item, a, cfg = items[oid], instances[oid], settings[oid]
            shape(item, "objectid transform printable")
            shape(a, "object_id instance_id transform offset")
            require(
                item.get("printable") == "1"
                and a.get("instance_id") == "0"
                and a.get("offset") == "0 0 0"
                and transform(a) == transform(item),
                "assembly mismatch",
            )
            tx, ty = transform(item)
            components = one(objects[oid], "components")
            shape(components, "", "component")
            component = one(components, "component")
            shape(component, "objectid transform")
            mid = component.attrib["objectid"]
            require(transform(component) == [0, 0] and mid not in used, "invalid component")
            used.add(mid)
            shape(cfg, "id", "metadata part")
            attrs = metadata(cfg)
            name = attrs.pop("name")
            support = attrs.pop("enable_support", "0")
            require(
                attrs == {"extruder": "1"}
                and support in ("0", "1")
                and name not in names
                and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _.-]{0,100}", name),
                "invalid object metadata",
            )
            group, material = label.lower().split()[:2]
            if " - " in label:
                guard = " Guards " in name
                require(
                    (guard and name.lower().startswith(group + " guards ") and material == "guards")
                    or (not guard and "-" + group + "-" in name and material == "boards"),
                    "wrong R6 group",
                )
            else:
                require(name.startswith(f"{group}-{material}-"), "wrong material or group")
            names.add(name)
            part = one(cfg, "part")
            shape(part, "id subtype", "metadata")
            require(
                part.attrib == dict(id=mid, subtype="normal_part")
                and metadata(part)
                in [dict(name=n, matrix=MATRIX) for n in (name, name.split(" Guards ")[-1])],
                "part mismatch",
            )
            vertices, triangles = geometry(objects[mid])
            (x, xx), (y, yy), (z, zz) = bounds(vertices)
            poly = [(u + tx - dx, v + ty - dy) for u, v in hull(vertices)]
            require(abs(z) < EPS and zz <= 325 and safe(poly), f"{name} outside printable area")
            for other in polygons:
                distance = gap(poly, other)
                require(distance >= 4 - EPS, f"{name} violates 4 mm clearance")
                gaps.append(distance)
            polygons.append(poly)
            parts.append(
                dict(
                    name=name,
                    support=support == "1",
                    triangles=len(triangles),
                    bbox=[x + tx, y + ty, z, xx - x, yy - y, zz - z],
                )
            )
        require(parts, "empty plate")
        if " - " in label:
            require(int(label.split(" - ")[1].split()[0]) == len(parts), "plate quantity mismatch")
        result.append(dict(id=i + 1, label=label, objects=parts, min_gap=min(gaps, default=None)))
    require(
        assigned == items.keys() and used | assigned == objects.keys(), "missing or unused objects"
    )
    return result
