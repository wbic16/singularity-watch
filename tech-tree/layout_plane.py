#!/usr/bin/env python3
"""Single-plane layout for the Kardashev 2.0 Tech Tree (task 32.5.10/7.5.10/6.5.9).

Will's direction (2026-11-29 12:24 CST): "too tall - flow all eras into
one view that tracks left to right in bands of equivalent complexity".

Supersedes the per-era panel placement of layout_civ.py (which stays in
the tree as the historical record of the EE 1450–1546 passes). The new
model:

- ONE plane. The x-axis is progression: dependency depth over the FULL
  anchor graph (longest path from a root, sub prereqs mapped to their
  parent anchor) — one shared depth scale for the whole tree, so the
  plan tracks left -> right from the foundations (depth 0) to the
  Kardashev endpoint. (Depths 0..13 over the original 232-node tree;
  the prehistory extension — task 30.10.8/12.10.16/10.11.15 — roots
  the plane at controlled fire and the same computation now runs
  0..38: the trunk and branch extend the plane left, unchanged in
  kind.)
- Bands of equivalent complexity are the depth columns: every tile in
  a column sits at the same dependency depth — the same complexity
  stratum — whatever era it belongs to. Eras flow across the bands
  (their depth ranges overlap: era-1 spans depths 0-3, era-5 spans
  10-13) and are carried as tile chips, axis range bars, and camera
  jump targets rather than as separate panels.
- Rows within a column: barycenter ordering against ALL prerequisite
  neighbours (in-era and cross-era alike, now that every edge is
  drawn), so related tiles sit adjacent and arrow crossings are
  minimised.

Layout is data ABOUT the graph, never a mutation of it: tree.json is
read-only here (its sha256 is asserted: the prehistory successor of
the 2 kW tree, TREE_SHA below; the 2 kW successor d6553d63… is its
parent — extend_tree.py derives one from the other).
Output: layout.json, validated before it is written (every anchor
placed exactly once, no shared cell, all 93 anchor edges present and
strictly left->right by depth).
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TREE_SHA = "1e050edb7e9cb631e4f37e50a9302df38f15da09bd6c1474b474342a88849a75"
FROZEN_SHA = "b8406ab2280b521d4d30aaeb83ad0390edd6f2ae83450f2512983ae83ca2cba5"

# Cell metrics — the builder asserts every tile's estimated content
# height fits TILE_H; uniform cells are what make every tile's world
# rectangle a pure function of this data.
TILE_W, TILE_H, GAP_X, GAP_Y, PAD, AXIS_H = 248, 304, 64, 30, 10, 64


def compute(tree):
    nodes = {n["id"]: n for n in tree["nodes"]}
    anchors = [n for n in tree["nodes"] if not n.get("part_of")]

    def anchor_of(nid):
        n = nodes[nid]
        return n["part_of"] if n.get("part_of") else nid

    # anchor-level prerequisite edges (subs mapped to parent anchors)
    pre = {}
    for a in anchors:
        ps = []
        for p in a["prereqs"]:
            pa = anchor_of(p)
            if pa != a["id"] and pa not in ps:
                ps.append(pa)
        pre[a["id"]] = ps
    dep = {a["id"]: [] for a in anchors}
    for a in anchors:
        for p in pre[a["id"]]:
            dep[p].append(a["id"])

    # depth = longest path from a root over the FULL anchor graph
    depth = {}

    def d(nid):
        if nid not in depth:
            depth[nid] = 0 if not pre[nid] else 1 + max(d(p) for p in pre[nid])
        return depth[nid]

    for a in anchors:
        d(a["id"])
    dmax = max(depth.values())

    edges, edges_in, edges_cross = [], [], []
    for a in anchors:
        for p in pre[a["id"]]:
            kind = "in" if nodes[p]["era"] == a["era"] else "cross"
            e = {"from": p, "to": a["id"], "kind": kind,
                 "from_era": nodes[p]["era"], "to_era": a["era"]}
            edges.append(e)
            (edges_in if kind == "in" else edges_cross).append(
                {"from": p, "to": a["id"]} if kind == "in" else e)

    # columns by global depth; rows by barycenter over all neighbours
    cols = {}
    for a in anchors:
        cols.setdefault(depth[a["id"]], []).append(a["id"])
    row = {}
    for c in sorted(cols):
        cols[c].sort(key=lambda i: (nodes[i]["era"], nodes[i]["start"],
                                    nodes[i]["name"]))
        for r, nid in enumerate(cols[c]):
            row[nid] = r
    for _ in range(10):
        for c in sorted(cols):
            def bary(nid):
                ns = [row[p] for p in pre[nid]]
                ns += [row[x] for x in dep[nid]]
                return (sum(ns) / len(ns)) if ns else row[nid]
            cols[c].sort(key=lambda i: (bary(i), nodes[i]["era"],
                                        nodes[i]["start"], nodes[i]["name"]))
            for r, nid in enumerate(cols[c]):
                row[nid] = r

    tiles = {}
    for c, members in cols.items():
        for r, nid in enumerate(members):
            tiles[nid] = {
                "era": nodes[nid]["era"], "depth": c, "col": c + 1,
                "row": r + 1,
                "x": PAD + c * (TILE_W + GAP_X),
                "y": PAD + AXIS_H + r * (TILE_H + GAP_Y),
            }
    rows_max = max(len(m) for m in cols.values())
    world = {"w": 2 * PAD + (dmax + 1) * TILE_W + dmax * GAP_X,
             "h": PAD + AXIS_H + rows_max * TILE_H + (rows_max - 1) * GAP_Y + PAD}

    bands = [{"depth": c, "col": c + 1, "count": len(cols[c]),
              "x": PAD + c * (TILE_W + GAP_X), "w": TILE_W}
             for c in sorted(cols)]
    eras = {}
    for era in tree["eras"]:
        mem = [a for a in anchors if a["era"] == era["id"]]
        ds = [depth[a["id"]] for a in mem]
        eras[era["id"]] = {
            "min_depth": min(ds), "max_depth": max(ds), "count": len(mem),
            "x0": PAD + min(ds) * (TILE_W + GAP_X),
            "x1": PAD + max(ds) * (TILE_W + GAP_X) + TILE_W,
            "cx": sum(tiles[a["id"]]["x"] + TILE_W / 2 for a in mem) / len(mem),
            "cy": sum(tiles[a["id"]]["y"] + TILE_H / 2 for a in mem) / len(mem),
        }

    # ---- validation (counts are the tree's own, never hard-coded:
    # the prehistory extension grows anchors 50 -> 82 and edges with
    # them; the invariants are the equalities, not the numbers)
    assert len(tiles) == len(anchors), (len(tiles), len(anchors))
    cells = {}
    for nid, t in tiles.items():
        key = (t["col"], t["row"])
        assert key not in cells, f"cell collision {key}"
        cells[key] = nid
        assert 0 <= t["x"] and t["x"] + TILE_W <= world["w"], nid
        assert 0 <= t["y"] and t["y"] + TILE_H <= world["h"], nid
    assert len(edges) == len(edges_in) + len(edges_cross), \
        (len(edges), len(edges_in), len(edges_cross))
    for e in edges:
        assert depth[e["from"]] < depth[e["to"]], e  # strictly left->right
    return {"tiles": tiles, "edges": edges, "edges_in": edges_in,
            "edges_cross": edges_cross, "bands": bands, "eras": eras,
            "world": world, "depth_max": dmax, "rows_max": rows_max}


def main():
    raw = (HERE / "tree.json").read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == TREE_SHA, f"tree.json is not the 2 kW successor: {sha}"
    tree = json.loads(raw)
    lay = compute(tree)
    out = {
        "source_tree_sha256": sha,
        "model": "single-plane",
        "note": ("Single-plane layout (Will, 2026-11-29: 'flow all eras "
                 "into one view that tracks left to right in bands of "
                 "equivalent complexity'). Columns are global dependency "
                 "depth over the full anchor graph; bands are the depth "
                 "columns; eras flow across the bands. Supersedes the "
                 "per-era panel placement computed over the frozen graph "
                 f"({FROZEN_SHA}) by layout_civ.py, kept as history."),
        "metrics": {"tileW": TILE_W, "tileH": TILE_H, "gapX": GAP_X,
                    "gapY": GAP_Y, "pad": PAD, "axisH": AXIS_H},
        "world": lay["world"], "depth_max": lay["depth_max"],
        "rows_max": lay["rows_max"], "bands": lay["bands"],
        "eras": lay["eras"], "tiles": lay["tiles"],
        "edges": lay["edges"], "edges_in": lay["edges_in"],
        "edges_cross": lay["edges_cross"],
    }
    (HERE / "layout.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"layout.json: single plane {lay['world']['w']}x{lay['world']['h']}, "
          f"{len(out['tiles'])} tiles, depths 0..{lay['depth_max']}, "
          f"{len(out['edges'])} edges ({len(out['edges_in'])} in-era, "
          f"{len(out['edges_cross'])} cross-era) — VALID")


if __name__ == "__main__":
    sys.exit(main())
