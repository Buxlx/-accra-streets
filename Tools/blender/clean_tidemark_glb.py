"""Clean up an exported TIDEMARK MPFB character GLB. Plain Python, no Blender.

1. MakeHuman's base mesh carries modelling helpers (tights, a floor-length skirt,
   a hair hood, joint cubes). MPFB hides them with a modifier, which the glTF
   export does not apply, so they show up in game as skin. Only the body is kept.
   The toes are dropped too: they are inside the boots and poked through them.
2. Skin, teeth and eyes exported as alpha-blended. Blended materials do not write
   depth, so teeth and eyeballs drew through the face. They are made opaque, or
   alpha-tested where the texture really is a cut-out (lashes, brows, hair).

Running it twice is safe. Usage: python3 clean_tidemark_glb.py in.glb [out.glb]
"""
import collections
import json
import struct
import sys

BODY_POINTS = 13380  # unique positions in the hm08 body, without helpers
FORMATS = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def trim_body(doc, read, write):
    """Keep only the visible body. Returns (vertices removed, triangles before, after)."""
    bodies = [mesh for mesh in doc["meshes"] if mesh.get("name") == "base"]
    if len(bodies) != 1 or len(bodies[0]["primitives"]) != 1:
        raise SystemExit("Expected one 'base' mesh with one primitive")
    primitive = bodies[0]["primitives"][0]

    positions = read(primitive["attributes"]["POSITION"])
    indices = [row[0] for row in read(primitive["indices"])]
    welded = {}
    parent = [welded.setdefault(tuple(round(c, 5) for c in p), i) for i, p in enumerate(positions)]

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for t in range(0, len(indices), 3):
        root = find(indices[t])
        for other in indices[t + 1:t + 3]:
            parent[find(other)] = root
    sizes = collections.Counter(find(i) for i in welded.values())
    body, points = sizes.most_common(1)[0]
    if points != BODY_POINTS:
        raise SystemExit(f"Largest piece has {points} points, expected the {BODY_POINTS}-point body")

    kept = [i for t in range(0, len(indices), 3) if find(indices[t]) == body
            for i in indices[t:t + 3]]
    # The boots are solid shells; without this the bare toes poke out the front.
    mesh_node = next(n for n in doc["nodes"] if n.get("mesh") == doc["meshes"].index(bodies[0]))
    names = [doc["nodes"][j].get("name", "") for j in doc["skins"][mesh_node["skin"]]["joints"]]
    joints = read(primitive["attributes"]["JOINTS_0"])
    weights = read(primitive["attributes"]["WEIGHTS_0"])
    toe = [names[j[w.index(max(w))]] in ("ball_l", "ball_r") for j, w in zip(joints, weights)]
    kept = [i for t in range(0, len(kept), 3) if not all(toe[k] for k in kept[t:t + 3])
            for i in kept[t:t + 3]]
    used = sorted(set(kept))
    removed = len(positions) - len(used)
    if removed:
        remap = {old: new for new, old in enumerate(used)}
        streams = [(i, "attribute") for i in primitive["attributes"].values()]
        for target in primitive.get("targets", []):
            streams += [(i, "target") for i in target.values()]
        for index, kind in streams:
            rows = read(index)
            write(index, [rows[i] for i in used], kind)
        write(primitive["indices"], [(remap[i],) for i in kept], "index")

    return removed, len(indices) // 3, len(kept) // 3


def clean(source, destination):
    raw = open(source, "rb").read()
    json_length = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20 + json_length])
    binary = bytearray(raw[28 + json_length:])
    views, accessors = doc["bufferViews"], doc["accessors"]

    def add_view(data, target=None):
        binary.extend(b"\0" * (-len(binary) % 4))
        view = {"buffer": 0, "byteOffset": len(binary), "byteLength": len(data)}
        if target:
            view["target"] = target
        binary.extend(data)
        views.append(view)
        return len(views) - 1

    def unpack(view_index, offset, fmt, count):
        view = views[view_index]
        start = view.get("byteOffset", 0) + offset
        stride = view.get("byteStride", struct.calcsize(fmt))
        return [struct.unpack_from(fmt, binary, start + stride * i) for i in range(count)]

    def read(index):
        accessor = accessors[index]
        width, code = WIDTHS[accessor["type"]], FORMATS[accessor["componentType"]]
        fmt, count = "<%d%s" % (width, code), accessor["count"]
        if "bufferView" in accessor:
            rows = unpack(accessor["bufferView"], accessor.get("byteOffset", 0), fmt, count)
        else:
            rows = [(0,) * width] * count
        sparse = accessor.get("sparse")
        if sparse:
            where, what = sparse["indices"], sparse["values"]
            at = unpack(where["bufferView"], where.get("byteOffset", 0),
                        "<" + FORMATS[where["componentType"]], sparse["count"])
            values = unpack(what["bufferView"], what.get("byteOffset", 0), fmt, sparse["count"])
            for (i,), value in zip(at, values):
                rows[i] = value
        return rows

    def write(index, rows, kind):
        """Store rows in fresh buffer views. kind: "attribute", "target" or "index"."""
        accessor = accessors[index]
        fmt = "<%d%s" % (WIDTHS[accessor["type"]], FORMATS[accessor["componentType"]])

        def pack(items):
            return b"".join(struct.pack(fmt, *item) for item in items)

        for key in ("bufferView", "byteOffset", "sparse"):
            accessor.pop(key, None)
        accessor["count"] = len(rows)
        if "min" in accessor:
            accessor["min"] = [min(column) for column in zip(*rows)]
            accessor["max"] = [max(column) for column in zip(*rows)]
        changed = [i for i, row in enumerate(rows) if any(row)] if kind == "target" else []
        if kind == "target" and len(changed) < 0.6 * len(rows):
            changed = changed or [0]  # glTF needs at least one sparse entry
            accessor["sparse"] = {
                "count": len(changed),
                "indices": {"componentType": 5125, "bufferView": add_view(
                    struct.pack("<%dI" % len(changed), *changed))},
                "values": {"bufferView": add_view(pack(rows[i] for i in changed))},
            }
        else:
            accessor["bufferView"] = add_view(pack(rows), 34963 if kind == "index" else 34962)

    # The mark makes a second run leave the geometry alone.
    extras = doc["asset"].setdefault("extras", {})
    if extras.get("tidemarkTrimmed"):
        report = "body already trimmed"
    else:
        removed, before, after = trim_body(doc, read, write)
        extras["tidemarkTrimmed"] = True
        report = f"removed {removed} hidden vertices, {before} -> {after} body triangles"

    for material in doc.get("materials", []):
        name = material.get("name", "").lower()
        if any(word in name for word in (".body", "teeth", "tongue")):
            mode, cutoff = "OPAQUE", None
        elif any(word in name for word in ("eyebrow", "eyelash")):
            mode, cutoff = "MASK", 0.35
        elif "low-poly" in name or "hair" in name:
            mode, cutoff = "MASK", 0.5
        else:
            continue
        material["alphaMode"] = mode
        material.pop("alphaCutoff", None)
        if cutoff is not None:
            material["alphaCutoff"] = cutoff

    # Repack the buffer so the dropped data is not downloaded.
    holders = []
    for accessor in accessors:
        holders.append(accessor)
        if "sparse" in accessor:
            holders += [accessor["sparse"]["indices"], accessor["sparse"]["values"]]
    holders = [h for h in holders + doc.get("images", []) if "bufferView" in h]
    wanted = sorted({h["bufferView"] for h in holders})
    packed, renumbered = bytearray(), {}
    for old in wanted:
        view = views[old]
        start = view.get("byteOffset", 0)
        packed.extend(b"\0" * (-len(packed) % 4))
        renumbered[old] = len(renumbered)
        data = binary[start:start + view["byteLength"]]
        view["byteOffset"] = len(packed)
        packed.extend(data)
    packed.extend(b"\0" * (-len(packed) % 4))
    for holder in holders:
        holder["bufferView"] = renumbered[holder["bufferView"]]
    doc["bufferViews"] = [views[old] for old in wanted]
    doc["buffers"][0]["byteLength"] = len(packed)

    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    with open(destination, "wb") as handle:
        handle.write(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(packed)))
        handle.write(struct.pack("<I4s", len(text), b"JSON") + text)
        handle.write(struct.pack("<I4s", len(packed), b"BIN\0") + packed)
    print("TIDEMARK_GLB_CLEAN", report)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    clean(sys.argv[1], sys.argv[-1])
