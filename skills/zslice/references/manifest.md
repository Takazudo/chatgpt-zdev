# Millimeter input and layout

Use [parts.json](../fixtures/parts.json) and [tile.json](../fixtures/tile.json) as a runnable pair. The top-level object must have `units` equal to `mm` and a nonempty `items` list. Each entry requires all fields below.

| Field | Meaning |
| --- | --- |
| id | Unique ASCII part key, up to 48 letters, digits, underscores or hyphens, starting with a letter or digit. The key h2d is reserved. |
| path | Relative local path below the manifest directory. Use simple file names, no links, hidden components or traversal. |
| qty | Integer from 1 to 256. A build accepts up to 512 separate objects. |
| case | Project key with the same syntax as id. Repeat to combine parts in a case. |
| group | body, lid30 or lid50 |
| material | board or guard, a separate plate family independent of filament slot |
| support | Boolean. Use true only where support is required. Check the result in Studio. |
| orientation | auto or a fixed number of degrees from −360 to 360 about Z. Supply the intended bottom face down. |
| protected_holes | List of short feature labels to preserve, or an empty list |
| split_hints | List of proposed split locations for design review only, or an empty list |

Hints use plain ASCII letters, digits, spaces and basic punctuation. Avoid private identifiers. Use an outward-wound closed ASCII or binary STL in millimeters, or JSON with `vertices` as XYZ triples and `triangles` as zero-based index triples. Keep meshes below 64 MB, 500,000 vertices and 1,000,000 faces. Check disconnected shells and self-intersections in the source. Edge pairing and signed volume alone cannot prove solid validity.

The packer tries existing plates before opening another, largest extent first. It tries 0° and 90°, a parallel direction beside a required diagonal, then other integer-degree diagonals. Candidate corners also accommodate pads. It measures distances between convex hulls of **all** vertices including tabs. The search is heuristic. A failure does not prove impossibility. Review orientation and any split in CAD, avoiding holes, joints and load-bearing features. Preserve the original topology and regenerate from an approved revision.

XY rotation is baked into vertices with Z normalized to zero. Plate origins advance by 420 mm across and −384 mm down with ceil(sqrt(plate count)) columns. Each copy gets distinct mesh, component, build and assembly references. The HTML draws projected triangles at plate coordinates so holes and tabs remain visible. The manifest lists inclusive plate ranges, angles, per-object global XYZ and width/depth/height in mm, and per-plate metrics when sliced. Rebuild with `--manifest out/source/parts.manifest.json` into a new folder. The retained source contains normalized mesh files without original STL headers.
