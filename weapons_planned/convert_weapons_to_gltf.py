#!/usr/bin/env python3
"""Convert weapons_planned/*.json into weapons/<name>/model.gltf.

Each JSON file describes a weapon as a list of box-like parts with
position / size / rotationZ / color (units: meters). Every part becomes
a node with a box mesh centered at its origin; the node provides the
translation and rotation. The JSON coordinate system is kept as-is:
+X along the barrel, +Y up, Z across the weapon.
"""
import base64
import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "weapons_planned"
OUT = ROOT / "weapons"


def hex_to_rgba(hex_str):
    hx = hex_str.lstrip("#")
    return (int(hx[0:2], 16) / 255.0,
            int(hx[2:4], 16) / 255.0,
            int(hx[4:6], 16) / 255.0,
            1.0)


def box_arrays(sx, sy, sz):
    """8 corners, duplicated per face (6 faces x 4 verts each).
    Returns (positions, normals, indices)."""
    hx, hy, hz = sx / 2.0, sy / 2.0, sz / 2.0
    corners = [
        (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
        (-hx, -hy, hz),  (hx, -hy, hz),  (hx, hy, hz),  (-hx, hy, hz),
    ]
    faces = [
        ((0, 0, -1), [0, 1, 2, 3]),
        ((0, 0, 1),  [4, 5, 6, 7]),
        ((-1, 0, 0), [0, 4, 7, 3]),
        ((1, 0, 0),  [1, 5, 6, 2]),
        ((0, -1, 0), [0, 1, 5, 4]),
        ((0, 1, 0),  [3, 2, 6, 7]),
    ]
    positions = []
    normals = []
    indices = []
    for normal, idx in faces:
        base = len(positions)
        for i in idx:
            positions.append(corners[i])
            normals.append(normal)
        indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])
    return positions, normals, indices


def build(gltf_out, model_name, parts):
    positions = []
    normals = []
    indices = []
    materials = []
    nodes = []
    meshes = []

    for i, part in enumerate(parts):
        sx = max(part["size"]["x"], 1e-6)
        sy = max(part["size"]["y"], 1e-6)
        sz = max(part["size"]["z"], 1e-6)
        p, n, idx = box_arrays(sx, sy, sz)
        positions.extend(p)
        normals.extend(n)
        base = len(indices)  # not needed for indices (they reference shared arrays only by value)
        # each part has its own indices; store as global offset here
        idx_global = [base + x for x in idx]

        # materials
        r, g, b, a = hex_to_rgba(part.get("color", "#808080"))
        materials.append({
            "name": f"{part.get('name', f'part_{i}')}",
            "pbrMetallicRoughness": {
                "baseColorFactor": [r, g, b, a],
                "metallicFactor": 0.15,
                "roughnessFactor": 0.85,
            },
            "doubleSided": True,
        })

        nodes.append({
            "name": part.get("name", f"part_{i}"),
            "translation": [
                part["position"]["x"],
                part["position"]["y"],
                part["position"]["z"],
            ],
            "rotation": [0.0, 0.0,
                         math.sin(part.get("rotationZ", 0.0) / 2.0),
                         math.cos(part.get("rotationZ", 0.0) / 2.0)],
            "mesh": i,
            "material": i,
        })
        meshes.append({"name": f"part_{i}", "primitives": []})
        # remember the per-part index count and vertex count for accessors
        meshes[i]["primitives"] = [{
            "attributes": {"POSITION": None, "NORMAL": None},
            "indices": None,
            "material": i,
        }]

    # Build one big buffer per part (positions/normals/indices), one accessor each
    buffer_views = []
    accessors = []
    blob = bytearray()

    def align(n):
        return (-n) % 4

    part_accessor_ranges = []
    cursor = 0
    for i, part in enumerate(parts):
        p, n, idx = box_arrays(
            max(part["size"]["x"], 1e-6),
            max(part["size"]["y"], 1e-6),
            max(part["size"]["z"], 1e-6),
        )
        pos_bytes = b"".join(struct.pack("<3f", *pp) for pp in p)
        norm_bytes = b"".join(struct.pack("<3f", *nn) for nn in n)
        idx_bytes = b"".join(struct.pack("<I", int(ii)) for ii in idx)

        pos_off = len(blob)
        blob.extend(pos_bytes); blob.extend(b"\x00" * align(len(blob)))
        pos_view = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": pos_off,
                             "byteLength": len(pos_bytes), "target": 34962})
        pos_acc = len(accessors)
        accessors.append({
            "bufferView": pos_view,
            "componentType": 5126,
            "count": len(p),
            "type": "VEC3",
            "min": [min(pp[j] for pp in p) for j in range(3)],
            "max": [max(pp[j] for pp in p) for j in range(3)],
        })

        norm_off = len(blob)
        blob.extend(norm_bytes); blob.extend(b"\x00" * align(len(blob)))
        norm_view = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": norm_off,
                             "byteLength": len(norm_bytes), "target": 34962})
        norm_acc = len(accessors)
        accessors.append({
            "bufferView": norm_view,
            "componentType": 5126,
            "count": len(n),
            "type": "VEC3",
        })

        idx_off = len(blob)
        blob.extend(idx_bytes); blob.extend(b"\x00" * align(len(blob)))
        idx_view = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": idx_off,
                             "byteLength": len(idx_bytes), "target": 34963})
        idx_acc = len(accessors)
        accessors.append({
            "bufferView": idx_view,
            "componentType": 5125,
            "count": len(idx),
            "type": "SCALAR",
        })

        meshes[i]["primitives"] = [{
            "attributes": {"POSITION": pos_acc, "NORMAL": norm_acc},
            "indices": idx_acc,
            "material": i,
        }]

    root_node = {
        "name": model_name,
        "children": list(range(1, len(nodes) + 1)),
        "rotation": [0.0, 0.7071067811865476, 0.0, 0.7071067811865476],  # +X (barrel) -> -Z (forward)
    }
    all_nodes = [root_node] + nodes

    gltf = {
        "asset": {"version": "2.0", "generator": "convert_weapons_to_gltf.py"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": all_nodes,
        "meshes": meshes,
        "materials": materials,
        "accessors": accessors,
        "bufferViews": buffer_views,
        "buffers": [{
            "byteLength": len(blob),
            "uri": "data:application/octet-stream;base64," + base64.b64encode(bytes(blob)).decode("ascii"),
        }],
    }
    return gltf


def main():
    for jf in sorted(SRC.glob("*.json")):
        data = json.loads(jf.read_text(encoding="utf-8"))
        gltf = build(OUT, jf.stem, data["parts"])
        outdir = OUT / jf.stem
        outdir.mkdir(parents=True, exist_ok=True)
        (outdir / "model.gltf").write_text(
            json.dumps(gltf, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(f"wrote {outdir / 'model.gltf'} ({len(data['parts'])} parts)")


if __name__ == "__main__":
    main()
