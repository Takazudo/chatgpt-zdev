# H2D verification in Codex Cloud

The text asset retains the reviewed H2D presets and nozzle arrays from the empty Studio template, with the three manual mapping fields applied. The writer reconstructs only five OPC members, using default namespaces for relationships and content types. No account, thumbnail, cached slice or separate toolpath file belongs in an editable project. The fixed preset contains Studio's standard machine macros. Never execute macros or accept arbitrary overrides.

Use 0.6/0.6 mm nozzles, Bambu PLA Basic slot 1 for every object, Generic PLA slot 2 retained, initial layer 0.30 mm, normal layer 0.24 mm, two walls, 15% infill, auto brim and print by layer. Verify project `filament_map_mode` Manual, `filament_map` ["2","2"], `filament_nozzle_map` ["1","1"] and original `physical_extruder_map` ["1","0"]. Each plate uses Manual and `filament_maps` "2 2". Check the right nozzle again after Studio normalization.

Keep X25–350 and Y0–320 mm, excluding X145–256 and Y310–326. Keep 2 mm from edges and the exclusion. Target at least 4 mm between hulls. Inspect actual supports and brim in addition to mesh bounds.

## Reproduce the Linux slice

Use the [official release](https://github.com/bambulab/BambuStudio/releases/tag/v02.09.02.65) on Linux x86-64 with Xvfb, xauth and the Ubuntu 22.04 runtime libraries. In private scratch download the named asset and check the release digest before running it. Keep the extraction trusted, including its libraries. Never use an executable selected by a manifest.

```bash
set -eu
asset=BambuStudio_ubuntu22.04-v02.09.02.65-20261208150728.AppImage
echo "324c25c83256177ef917cc7aeaccab564e9b669aa74d232973affdc7ee8ef099  $asset" | sha256sum -c -
chmod u+x "$asset"
"./$asset" --appimage-extract
studio="$PWD/squashfs-root/AppRun"
xvfb-run -a "$studio" --help
project=$(realpath /path/to/Example.3mf)
run=$(mktemp -d)
cd "$run"
mkdir data
xvfb-run -a "$studio" --debug 4 --arrange 0 --orient 0 --datadir "$PWD/data" --slice 0 "$project" >studio.log 2>&1
```

Use a new directory and datadir for every project and retry. Confirm the process exit, result.json return_code 0 and Success., exact plate IDs, object names, triangle counts, bounding boxes, slot 1 usage, seconds, grams and each warning_message. The CLI's optional Studio mode additionally uses `--export-3mf audit.3mf` in temporary scratch to check normalized names, settings and support/brim extrusion bounds. Keep this export private and delete it after inspection. No printer connection is required.

Inspect every log even on success. Record Qhull narrow initial hull warnings with nearby mesh diagnostics. Check T1001 against the preset start macro and T65535 and T65279 separately against the end macro. Report any invalid T command messages without suppressing them or inferring firmware compatibility. Investigate fill errors, missing presets or display failures separately. Where Studio reports overlap, unsupported cantilevers or mapping problems, correct placement, per-object support or mapping and re-run. Preserve the editable input. A successful slice provides no physical approval.

The plate preview lists up to 12 diagnostic categories per project, with messages limited to 160 characters. ZFiller, Qhull and invalid T commands appear first. Read the full recorded categories, counts and plate associations in `manifest.json`. Plate associations follow the current processing context in the log. Check the private log for attribution. In particular, review recurring ZFiller errors in floating concentric fill even when the plate warning field is empty.
