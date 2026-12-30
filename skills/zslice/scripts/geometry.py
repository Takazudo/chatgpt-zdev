"""Rigid mesh transformations and conservative convex clearance in millimeters."""

import json
import math
import struct
from collections import Counter
from dataclasses import dataclass
from itertools import product


def require(test, message):
    if not test:
        raise ValueError(message)


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), "duplicate JSON key")
    return dict(pairs)


def parse(data):
    return json.loads(data.decode("utf8"), object_pairs_hook=unique)


def mesh(path):
    require(path.stat().st_size <= 64_000_000, "oversized mesh")
    data = path.read_bytes()
    if path.suffix.lower() == ".json":
        obj = parse(data)
        require(set(obj) == {"vertices", "triangles"}, "unexpected mesh fields")
        return obj["vertices"], obj["triangles"]
    require(path.suffix.lower() == ".stl", "expected mm STL or mesh JSON")
    if len(data) >= 84 and len(data) == 84 + 50 * struct.unpack_from("<I", data, 80)[0]:
        points = (t[i : i + 3] for t in struct.iter_unpack("<12fH", data[84:]) for i in (3, 6, 9))
    else:
        lines = iter(s.strip() for s in data.decode("ascii").splitlines() if s.strip())
        require(next(lines, "").startswith("solid"), "invalid STL")
        points = []
        for line in lines:
            if line.startswith("endsolid"):
                require(next(lines, None) is None, "trailing STL data")
                break
            require(
                line.startswith("facet normal ") and next(lines, "") == "outer loop",
                "invalid facet",
            )
            for _ in range(3):
                v = next(lines, "").split()
                require(len(v) == 4 and v[0] == "vertex", "invalid vertex")
                points.append(tuple(map(float, v[1:])))
            require(next(lines, "") == "endloop" and next(lines, "") == "endfacet", "bad facet end")
        else:
            raise ValueError("missing endsolid")
    index = {}
    ids = [index.setdefault(point, len(index)) for point in points]
    return list(index), [ids[i : i + 3] for i in range(0, len(ids), 3)]


def number(n):
    return type(n) in (int, float) and -1e6 <= n <= 1e6


def validate(vertices, triangles):
    require(4 <= len(vertices) <= 500000 and 4 <= len(triangles) <= 1000000, "invalid mesh size")
    require(all(len(v) == 3 and all(map(number, v)) for v in vertices), "invalid vertex")
    edges = Counter()
    volume = 0
    for t in triangles:
        require(
            len(t) == 3 and all(type(i) is int and 0 <= i < len(vertices) for i in t),
            "invalid triangle index",
        )
        i, j, k = t
        a, b, c = (vertices[u] for u in t)
        u, v = ([p - q for p, q in zip(x, a)] for x in (b, c))
        normal = [u[d - 2] * v[d - 1] - u[d - 1] * v[d - 2] for d in range(3)]
        require(any(normal), "degenerate triangle")
        volume += sum(p * q for p, q in zip(a, normal))
        edges.update(((i, j), (j, k), (k, i)))
    require(
        len({a for a, b in edges}) == len(vertices)
        and volume > 0
        and all(n == 1 and edges[b, a] == 1 for (a, b), n in edges.items()),
        "open, inverted or non-manifold mesh",
    )


def turn(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def hull(vertices):
    points = sorted(set((x, y) for x, y, *_ in vertices))

    def chain(seq):
        result = []
        for p in seq:
            while len(result) > 1 and turn(result[-2], result[-1], p) <= 0:
                result.pop()
            result.append(p)
        return result[:-1]

    poly = chain(points) + chain(reversed(points))
    require(len(poly) >= 3, "empty projection")
    return poly


def sides(poly):
    return zip(poly, poly[1:] + poly[:1])


def gap(a, b):
    # Separating axes detect crossings and containment before segment distances.
    if not any(
        all(turn(p, q, r) < 0 for r in other)
        for one, other in ((a, b), (b, a))
        for p, q in sides(one)
    ):
        return 0
    best = math.inf
    for one, other in ((a, b), (b, a)):
        for (x, y), (xx, yy) in sides(one):
            dx, dy = xx - x, yy - y
            for u, v in other:
                t = max(0, min(1, ((u - x) * dx + (v - y) * dy) / (dx * dx + dy * dy)))
                best = min(best, math.hypot(u - x - t * dx, v - y - t * dy))
    return best


EXCLUSION = [(145, 310), (256, 310), (256, 326), (145, 326)]
EPS = 1e-6


def safe(poly):
    return all(27 - EPS <= x <= 348 + EPS and 2 - EPS <= y <= 318 + EPS for x, y in poly) and (
        max(y for x, y in poly) <= 308 or gap(poly, EXCLUSION) >= 2 - EPS
    )


def rotate(vertices, angle):
    radians = math.radians(angle)
    s, c = math.sin(radians), math.cos(radians)
    return [(x * c - y * s, x * s + y * c, z) for x, y, z in vertices]


def bounds(points):
    return [(min(d), max(d)) for d in zip(*points)]


@dataclass
class Part:
    name: str
    support: bool
    vertices: list
    triangles: list
    orientation: object
    angle: float = 0
    poly: list = None
    xy: tuple = None


def candidates(poly, plate):
    (_, w), (_, h) = bounds(poly)
    if w > 321 + EPS or h > 316 + EPS:
        return
    xs = [27, 348 - w, (375 - w) / 2]
    ys = [2, 318 - h, (320 - h) / 2, 308 - h]
    for prev in plate:
        (x0, x1), (y0, y1) = bounds(prev.poly)
        xs.extend([x1 + 4, x0 - w - 4, x0, x1 - w])
        ys.extend([y1 + 4, y0 - h - 4, y0, y1 - h])
    if not plate and max(w, h) > 300:
        yield (375 - w) / 2, (310 - h) / 2
    for x, y in product(dict.fromkeys(xs), dict.fromkeys(ys)):
        if 27 - EPS <= x <= 348 - w + EPS and 2 - EPS <= y <= 318 - h + EPS:
            yield x, y
    # Project onto the previous long edge to nest a parallel shorter rail.
    for prev in plate:
        p, q = max(sides(prev.poly), key=lambda edge: math.dist(*edge))
        dx, dy = q[0] - p[0], q[1] - p[1]
        for sign in (1, -1):
            nx, ny = -sign * dy / math.dist(p, q), sign * dx / math.dist(p, q)
            if min(abs(nx), abs(ny)) < 1e-8:
                continue
            offset = (
                max(x * nx + y * ny for x, y in prev.poly)
                + 4
                - min(x * nx + y * ny for x, y in poly)
            )
            for x in xs:
                yield x, (offset - x * nx) / ny
            for y in ys:
                yield (offset - y * ny) / nx, y


def area(poly):
    return abs(sum(a[0]*b[1] - a[1]*b[0] for a, b in sides(poly))) / 2


def place(part, plate):
    angles = [part.orientation]
    if part.orientation == "auto":
        angles = [0, 90] + [p.angle + a for p in plate for a in (0, 90)]
        angles.extend(a for i in range(45) for a in (45 - i, 45 + i, -45 + i, -45 - i))
    outline = [(x, y, 0) for x, y in hull(part.vertices)]
    # No rotation can fit two disjoint hulls larger than the usable rectangle.
    if plate and area(outline) + sum(area(p.poly) for p in plate) > 321 * 316 + EPS:
        return False
    for angle in dict.fromkeys(angles):
        rotated = rotate(outline, angle)
        (x0, _), (y0, _), _ = bounds(rotated)
        poly = [(x - x0, y - y0) for x, y, z in rotated]
        for x, y in candidates(poly, plate):
            moved = [(u + x, v + y) for u, v in poly]
            if safe(moved) and all(gap(moved, other.poly) >= 4 - EPS for other in plate):
                z0 = min(v[2] for v in part.vertices)
                part.vertices = [
                    (u - x0, v - y0, z - z0) for u, v, z in rotate(part.vertices, angle)
                ]
                part.angle, part.poly, part.xy = angle, moved, (x, y)
                plate.append(part)
                return True
    return False


def pack(parts):
    plates = []
    for part in sorted(parts, key=lambda p: -max(b - a for a, b in bounds(p.vertices)[:2])):
        if not any(place(part, plate) for plate in plates):
            plates.append([])
            require(
                place(part, plates[-1]), f"{part.name} cannot fit, review split hints and holes"
            )
    return plates
